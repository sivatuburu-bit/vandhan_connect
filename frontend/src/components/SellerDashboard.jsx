
import { useEffect, useState } from "react";
import axios from "axios";
import { useAuthStore } from "../store/useAuthStore";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:5001/api";

export default function SellerDashboard({ onClose }) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = useAuthStore.getState().token;

    axios.get(`${API}/products/my`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then((res) => {
        setProducts(res.data.items || []);
      })
      .catch((err) => {
        console.error("SELLER DASHBOARD ERROR:", err.response?.status, err.response?.data || err.message);
        
        setError(
          err.response?.data?.message || "Unable to load your products."
        );
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-black/40 p-4">
      <div className="mx-auto mt-8 max-w-4xl rounded-2xl bg-white p-6 shadow-xl">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-forest">
              Seller Dashboard
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Manage your listed products
            </p>
          </div>

          <button
            onClick={onClose}
            className="rounded-lg border px-4 py-2 hover:bg-slate-100"
          >
            Close
          </button>
        </div>

        <div className="mt-6 rounded-xl bg-emerald-50 p-5">
          <p className="text-sm text-emerald-700">My Products</p>
          <p className="mt-1 text-3xl font-bold text-forest">
            {products.length}
          </p>
        </div>

        {loading && (
          <p className="py-8 text-center text-slate-500">
            Loading your products...
          </p>
        )}

        {error && (
          <p className="mt-5 rounded-lg bg-red-50 p-4 text-red-600">
            {error}
          </p>
        )}

        {!loading && !error && (
          <div className="mt-6 space-y-4">
            {products.length === 0 ? (
              <p className="py-8 text-center text-slate-500">
                You have not added any products yet.
              </p>
            ) : (
              products.map((product) => (
                <div
                  key={product._id}
                  className="flex items-center justify-between gap-4 rounded-xl border p-4"
                >
                  <div>
                    <h3 className="font-bold">{product.name}</h3>
                    <p className="text-sm text-slate-500">
                      {product.category}
                    </p>
                    <p className="mt-1 font-bold text-forest">
                      ₹{Number(product.price).toFixed(2)}
                    </p>
                  </div>

                  <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700">
                    {product.status}
                  </span>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
}
