
import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";

export const useCartStore = create(
  persist(
    (set) => ({
      items: [],

      addItem: (product) => set((state) => {
        const existing = state.items.find(
          (item) => item._id === product._id
        );

        if (existing) {
          return {
            items: state.items.map((item) =>
              item._id === product._id
                ? { ...item, quantity: item.quantity + 1 }
                : item
            )
          };
        }

        return {
          items: [...state.items, { ...product, quantity: 1 }]
        };
      }),

      increaseQuantity: (productId) => set((state) => ({
        items: state.items.map((item) =>
          item._id === productId
            ? { ...item, quantity: item.quantity + 1 }
            : item
        )
      })),

      decreaseQuantity: (productId) => set((state) => ({
        items: state.items
          .map((item) =>
            item._id === productId
              ? { ...item, quantity: item.quantity - 1 }
              : item
          )
          .filter((item) => item.quantity > 0)
      })),

      removeItem: (productId) => set((state) => ({
        items: state.items.filter((item) => item._id !== productId)
      })),

      clearCart: () => set({ items: [] }),
    }),
    {
      name: "vandhan-cart-storage",
      storage: createJSONStorage(() => localStorage),
    }
  )
);
