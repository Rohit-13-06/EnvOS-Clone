import {
  Collaborator,
  CollaboratorRole,
  RoomPolicies,
  RoomState,
} from "@/types/workspace";
import { supabase } from "@/lib/supabase";
import type { RealtimeChannel } from "@supabase/supabase-js";

const STORAGE_PREFIX = "envos_room_state_";
const CLIENT_TAB_ID =
  typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
    ? crypto.randomUUID()
    : `tab_${Math.random().toString(36).slice(2)}`;

const activeRealtimeChannels = new Map<string, RealtimeChannel>();

export type RoomSyncEvent =
  | { type: "STATE_UPDATE"; payload: RoomState }
  | { type: "WORKSPACE_START"; payload: { roomCode: string; launchedAt: number } }
  | { type: "WORKSPACE_DISCARD"; payload: { roomCode: string } }
  | { type: "MEMBER_JOIN"; payload: Collaborator }
  | { type: "PING"; payload: { memberId: string } }
  | { type: "CHAT_MESSAGE"; payload: any }
  | { type: "NOTES_UPDATE"; payload: { notes: string; sender?: string } }
  | { type: "FILES_UPDATE"; payload: { files: Record<string, string>; senderId?: string } }
  | {
      type: "CURSOR_MOVE";
      payload: {
        memberId: string;
        name: string;
        x: number; // percentage 0-100
        y: number; // percentage 0-100
        color: string;
      };
    };

export const DEFAULT_POLICIES: RoomPolicies = {
  allowPty: true,
  autoAdmit: false,
  maskSecrets: true,
  ansiCompression: true,
};

export const INITIAL_COLLABORATORS: Collaborator[] = [];

export function getInitialRoomState(
  roomCode: string,
  workspaceName = "dev-runtime",
  hostName = "Host"
): RoomState {
  return {
    roomCode: roomCode.toUpperCase(),
    workspaceName,
    runner: "Laptop 2 Ready",
    targetPath: `./workspaces/ws_${roomCode.toUpperCase()}`,
    status: "lobby",
    hostName,
    policies: { ...DEFAULT_POLICIES },
    collaborators: [],
  };
}

export function loadRoomState(roomCode: string): RoomState {
  if (typeof window === "undefined") {
    return getInitialRoomState(roomCode);
  }

  const key = `${STORAGE_PREFIX}${roomCode.toUpperCase()}`;
  const stored = localStorage.getItem(key);
  if (stored) {
    try {
      const parsed = JSON.parse(stored) as RoomState;
      // Filter out any stale mock collaborators from previous sessions
      const cleanCollaborators = (parsed.collaborators || []).filter(
        (c) =>
          !["user-rahul-patel", "user-sneha-roy", "user-alex-vance", "user-host-krishna"].includes(c.id) &&
          !["Rahul Patel", "Sneha Roy", "Alex Vance", "Krishna"].includes(c.name)
      );
      return {
        ...parsed,
        collaborators: cleanCollaborators,
      };
    } catch {
      // Fallback
    }
  }

  const initialState = getInitialRoomState(roomCode);
  localStorage.setItem(key, JSON.stringify(initialState));
  return initialState;
}

export function persistRoomState(state: RoomState): void {
  if (typeof window === "undefined") return;

  const key = `${STORAGE_PREFIX}${state.roomCode.toUpperCase()}`;
  localStorage.setItem(key, JSON.stringify(state));

  // Broadcast to other tabs
  try {
    const channel = new BroadcastChannel(`envos_channel_${state.roomCode.toUpperCase()}`);
    channel.postMessage({ type: "STATE_UPDATE", payload: state });
    channel.close();
  } catch {
    // BroadcastChannel unsupported or restricted
  }
}

export function broadcastRoomEvent(roomCode: string, event: RoomSyncEvent): void {
  if (typeof window === "undefined") return;
  const code = roomCode.toUpperCase();

  // 1. Instant same-browser tab synchronization
  try {
    const channel = new BroadcastChannel(`envos_channel_${code}`);
    channel.postMessage(event);
    channel.close();
  } catch {
    // broadcast failed
  }

  // 2. Cross-device Supabase Realtime broadcast
  try {
    const rtChannel = activeRealtimeChannels.get(code);
    if (rtChannel) {
      rtChannel
        .send({
          type: "broadcast",
          event: "room_event",
          payload: { ...event, _senderTabId: CLIENT_TAB_ID },
        })
        .catch(() => {});
    }
  } catch {
    // ignore realtime send errors when offline
  }
}

export function subscribeToRoomEvents(
  roomCode: string,
  callback: (event: RoomSyncEvent) => void
): () => void {
  if (typeof window === "undefined") return () => {};

  const code = roomCode.toUpperCase();
  let channel: BroadcastChannel | null = null;

  try {
    channel = new BroadcastChannel(`envos_channel_${code}`);
    channel.onmessage = (ev) => {
      if (ev.data) {
        callback(ev.data as RoomSyncEvent);
      }
    };
  } catch {
    channel = null;
  }

  // Cross-device Supabase Realtime subscription
  let rtChannel: RealtimeChannel | null = null;
  try {
    rtChannel = supabase
      .channel(`envos_room_${code}`, {
        config: { broadcast: { self: false } },
      })
      .on("broadcast", { event: "room_event" }, (msg) => {
        const data = msg?.payload as (RoomSyncEvent & { _senderTabId?: string }) | undefined;
        if (data && data._senderTabId !== CLIENT_TAB_ID) {
          callback(data as RoomSyncEvent);
        }
      })
      .subscribe();
    activeRealtimeChannels.set(code, rtChannel);
  } catch {
    rtChannel = null;
  }

  // Storage fallback for cross-tab notification
  const handleStorage = (e: StorageEvent) => {
    if (e.key === `${STORAGE_PREFIX}${code}` && e.newValue) {
      try {
        const parsed = JSON.parse(e.newValue);
        callback({ type: "STATE_UPDATE", payload: parsed });
      } catch {
        // ignore
      }
    }
  };

  window.addEventListener("storage", handleStorage);

  return () => {
    if (channel) {
      channel.close();
    }
    if (rtChannel) {
      activeRealtimeChannels.delete(code);
      supabase.removeChannel(rtChannel).catch(() => {});
    }
    window.removeEventListener("storage", handleStorage);
  };
}
