
import { useEffect, useState } from "react";
import axios from "axios";
import { ShoppingBasket, Leaf, Search, MapPin, Sprout, ArrowRight, X, Minus, Plus, Trash2 } from "lucide-react";
import { useCartStore } from "./store/useCartStore";
import Login from "./components/Login";
import Register from "./components/Register";
import { useAuthStore } from "./store/useAuthStore";
import SellerDashboard from "./components/SellerDashboard";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:5000/api";

const demoProducts = [
  { _id: "demo-1", name: "Natural Forest Honey", category: "Forest Products", price: 280, description: "Naturally sourced honey from rural producers.", image_url: "" },
  { _id: "demo-2", name: "Traditional Bamboo Basket", category: "Handicrafts", price: 350, description: "Handcrafted bamboo utility basket.", image_url: "" },
  { _id: "demo-3", name: "Andhra Tamarind", category: "Farm & Forest Produce", price: 120, description: "Locally collected and carefully packed tamarind.", image_url: "" },
];

export default function App() {
  const [products, setProducts] = useState(demoProducts);
  const [query, setQuery] = useState("");
  const [apiStatus, setApiStatus] = useState("Connecting...");
  const [cartOpen, setCartOpen] = useState(false);

  const items = useCartStore((state) => state.items);
  const addItem = useCartStore((state) => state.addItem);
  const clearCart = useCartStore((state) => state.clearCart);
  const increaseQuantity = useCartStore((state) => state.increaseQuantity);
  const decreaseQuantity = useCartStore((state) => state.decreaseQuantity);
  const total = items.reduce((sum, item) => sum + Number(item.price) * item.quantity, 0);
  const [sellerDashboardOpen, setSellerDashboardOpen] = useState(false);
  const [authMode, setAuthMode] = useState(null);

  const user = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);

  useEffect(() => {
    axios.get(`${API}/health`)
      .then((res) => setApiStatus(`API ${res.data.success ? "connected" : "available"}`))
      .catch(() => setApiStatus("Demo mode"));

    axios.get(`${API}/products`)
  .then((res) => {
    console.log("API PRODUCTS:", res.data.items);
    if (res.data.items?.length) {
      setProducts(res.data.items);
    }
  })
  .catch((error) => {
    console.error("PRODUCT API ERROR:", error);
  });
  }, []);
  const filtered = products.filter((p) =>
    `${p.name} ${p.category} ${p.description || ""}`.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-[#fbfaf6] text-slate-800">
      <header className="border-b border-emerald-900/10 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
          <a href="#" className="flex items-center gap-2 text-xl font-extrabold text-forest">
            <span className="rounded-xl bg-leaf p-2"><Leaf size={22}/></span>
            Vandhan Connect
          </a>

          <div className="flex items-center gap-3 text-sm font-semibold">
  <span className="hidden text-slate-500 sm:inline">{apiStatus}</span>

  {user ? (
    <>
      
      
      {user.role === "seller" && (
  <button
    onClick={() => setSellerDashboardOpen(true)}
    className="rounded-full border border-emerald-900/20 px-4 py-2 hover:bg-emerald-50"
  >
    Seller Dashboard
  </button>
)}

      <button
        onClick={logout}
        className="rounded-full border border-emerald-900/20 px-4 py-2 hover:bg-emerald-50"
      >
        Logout
      </button>
    </>
  ) : (
    <>
      <button
        onClick={() => setAuthMode("login")}
        className="rounded-full border border-emerald-900/20 px-4 py-2 hover:bg-emerald-50"
      >
        Login
      </button>

      <button
        onClick={() => setAuthMode("register")}
        className="rounded-full bg-forest px-4 py-2 text-white hover:bg-emerald-900"
      >
        Register
      </button>
    </>
  )}

  <button
    onClick={() => setCartOpen(true)}
    className="flex items-center gap-2 rounded-full bg-leaf px-4 py-2 text-forest hover:bg-emerald-100"
  >
    <ShoppingBasket size={17}/>
    Cart ({items.reduce((n, p) => n + p.quantity, 0)})
  </button>
</div>
      </div>
      </header>

      <main className="mx-auto max-w-7xl px-5">
        <section className="my-8 overflow-hidden rounded-3xl bg-forest px-7 py-12 text-white md:px-14 md:py-16">
          <div className="max-w-2xl">
            <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/10 px-4 py-2 text-sm">
              <Sprout size={16}/> Supporting rural livelihoods
            </div>
            <h1 className="text-4xl font-black leading-tight md:text-6xl">From Rural Producers to Every Home.</h1>
            <p className="mt-5 max-w-xl text-base leading-7 text-emerald-50 md:text-lg">
              Discover forest produce, farm essentials and handmade products directly from rural communities.
            </p>
            <a href="#marketplace" className="mt-8 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 font-bold text-forest">
              Explore products <ArrowRight size={18}/>
            </a>
          </div>
        </section>

        <section className="mb-8 grid gap-4 sm:grid-cols-3">
          {[
            ["Direct connection", "Discover products from rural producers"],
            ["Local craftsmanship", "Support traditional skills and livelihoods"],
            ["Clear product details", "Know what you are buying and where it comes from"],
          ].map(([title, body]) => (
            <div key={title} className="rounded-2xl border border-emerald-900/10 bg-white p-5">
              <h3 className="font-bold text-forest">{title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-500">{body}</p>
            </div>
          ))}
        </section>

        <section id="marketplace" className="pb-16">
          <div className="mb-5 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
            <div>
              <p className="text-sm font-bold uppercase tracking-widest text-emerald-700">Marketplace</p>
              <h2 className="mt-1 text-3xl font-extrabold">Explore local products</h2>
            </div>
            <label className="flex items-center gap-2 rounded-xl border bg-white px-4 py-3 sm:w-80">
              <Search size={18} className="text-slate-400"/>
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search products..." className="w-full outline-none"/>
            </label>
          </div>

          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {filtered.map((product) => (
              <article key={product._id} className="overflow-hidden rounded-2xl border border-emerald-900/10 bg-white">
                <div className="flex h-44 items-center justify-center bg-gradient-to-br from-leaf to-earth">
                  {product.image_url ? <img src={product.image_url} alt={product.name} className="h-full w-full object-cover"/> : <Sprout size={48} className="text-forest/50"/>}
                </div>
                <div className="p-5">
                  <p className="text-xs font-bold uppercase tracking-wide text-emerald-700">{product.category}</p>
                  <h3 className="mt-2 text-lg font-bold">{product.name}</h3>
                  <p className="mt-2 min-h-12 text-sm leading-6 text-slate-500">{product.description}</p>
                  <div className="mt-4 flex items-center justify-between">
                    <span className="text-xl font-extrabold text-forest">₹{Number(product.price).toFixed(2)}</span>
                    <button onClick={() => addItem(product)} className="rounded-lg bg-forest px-4 py-2 text-sm font-bold text-white hover:bg-emerald-900">Add to cart</button>
                  </div>
                </div>
              </article>
            ))}
          </div>

          {filtered.length === 0 && <p className="rounded-xl bg-white p-8 text-center text-slate-500">No matching products found.</p>}
        </section>
      </main>

      <footer className="bg-[#173d2a] px-5 py-8 text-center text-sm text-emerald-50">
        <p className="font-bold">Vandhan Connect</p>
        <p className="mt-2 opacity-80">Connecting rural producers and customers with care.</p>
        <p className="mt-2 flex items-center justify-center gap-1 opacity-70"><MapPin size={14}/> Andhra Pradesh, India</p>
      </footer>

      {cartOpen && (
        <div className="fixed inset-0 z-50 flex justify-end bg-black/40" onClick={() => setCartOpen(false)}>
          <div className="h-full w-full max-w-md overflow-y-auto bg-white p-6 shadow-xl" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between border-b pb-4">
              <h2 className="text-2xl font-bold text-forest">Your Cart</h2>
              <button onClick={() => setCartOpen(false)} aria-label="Close cart">
                <X size={24}/>
              </button>
            </div>

            {items.length === 0 ? (
              <p className="py-12 text-center text-slate-500">Your cart is empty.</p>
            ) : (
              <>
                <div className="divide-y">
                  
{items.map((item) => (
  <div key={item._id} className="flex items-center justify-between gap-3 py-5">
    <div className="min-w-0">
      <h3 className="font-bold">{item.name}</h3>

      <p className="text-sm text-slate-500">
        ₹{Number(item.price).toFixed(2)} × {item.quantity}
      </p>

      <p className="font-semibold text-forest">
        ₹{(Number(item.price) * item.quantity).toFixed(2)}
      </p>

      <div className="mt-3 flex items-center gap-3">
        <button
          onClick={() => decreaseQuantity(item._id)}
          className="rounded-lg border p-2 hover:bg-slate-100"
        >
          <Minus size={16}/>
        </button>

        <span className="font-bold">{item.quantity}</span>

        <button
          onClick={() => increaseQuantity(item._id)}
          className="rounded-lg border p-2 hover:bg-slate-100"
        >
          <Plus size={16}/>
        </button>
      </div>
    </div>

    <button
      onClick={() => useCartStore.getState().removeItem(item._id)}
      className="rounded-lg p-2 text-red-600 hover:bg-red-50"
      aria-label={`Remove ${item.name}`}
    >
      <Trash2 size={18}/>
    </button>
  </div>
))}

                </div>

                <div className="mt-6 border-t pt-5">
                  <div className="flex justify-between text-lg font-bold">
                    <span>Total</span>
                    <span>₹{total.toFixed(2)}</span>
                  </div>
                  <button onClick={clearCart} className="mt-5 w-full rounded-xl border border-red-200 py-3 font-semibold text-red-600 hover:bg-red-50">
                    Clear Cart
                  </button>
                  <p className="mt-3 text-xs text-slate-500">Checkout and payment will be added in a later module.</p>
                </div>
              </>
            )}
          </div>
        </div>
            )}

      {authMode === "login" && (
        <Login
          onClose={() => setAuthMode(null)}
          onSwitchToRegister={() => setAuthMode("register")}
        />
      )}

      {authMode === "register" && (
        <Register
          onClose={() => setAuthMode(null)}
          onSwitchToLogin={() => setAuthMode("login")}
        />
      )}
      {sellerDashboardOpen && user?.role === "seller" && (
  <SellerDashboard
    onClose={() => setSellerDashboardOpen(false)}
  />
)}
    </div>
  );
}
