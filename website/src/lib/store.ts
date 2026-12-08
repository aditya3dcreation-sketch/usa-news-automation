import { create } from "zustand";
import { FLAVOURS, N } from "./data";

type State = {
  active: number;
  dir: 1 | -1;
  ready: boolean;
  entered: boolean;
  menu: boolean;
  open: number | null;
  cart: Record<string, number>;
  toast: { msg: string; key: number } | null;
  setActive: (i: number, dir?: 1 | -1) => void;
  next: (d: 1 | -1) => void;
  setReady: () => void;
  setEntered: () => void;
  setMenu: (v: boolean) => void;
  setOpen: (i: number | null) => void;
  add: (id: string, n?: number, quiet?: boolean) => void;
  showToast: (msg: string) => void;
};

const wrap = (i: number) => ((i % N) + N) % N;

export const useStore = create<State>((set, get) => ({
  active: 0,
  dir: 1,
  ready: false,
  entered: false,
  menu: false,
  open: null,
  cart: {},
  toast: null,
  setActive: (i, dir) => {
    const cur = get().active;
    const to = wrap(i);
    if (to === cur) return;
    let d = dir;
    if (!d) {
      const fwd = wrap(to - cur);
      d = fwd <= N / 2 ? 1 : -1;
    }
    set({ active: to, dir: d });
  },
  next: (d) => get().setActive(get().active + d, d),
  setReady: () => set({ ready: true }),
  setEntered: () => set({ entered: true }),
  setMenu: (v) => set({ menu: v }),
  setOpen: (i) => set({ open: i }),
  add: (id, n = 1, quiet = false) => {
    const cart = { ...get().cart, [id]: (get().cart[id] || 0) + n };
    set({ cart });
    if (!quiet) {
      const f = FLAVOURS.find((x) => x.id === id);
      get().showToast(`${f ? f.name : "Can"} added to your cart`);
    }
  },
  showToast: (msg) => set({ toast: { msg, key: Date.now() } }),
}));

export const cartCount = (c: Record<string, number>) =>
  Object.values(c).reduce((a, b) => a + b, 0);
