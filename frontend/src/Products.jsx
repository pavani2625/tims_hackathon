import React, { useEffect, useState } from "react";

function Products({ token, role }) {
  const [products, setProducts] = useState([]);
  const [form, setForm] = useState({
    name: "",
    category: "",
    stock: 0,
    reorder_point: 1,
  });

  const fetchProducts = async () => {
    const res = await fetch("http://127.0.0.1:5000/products", {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    setProducts(data);
  };

  const addProduct = async (e) => {
    e.preventDefault();
    await fetch("http://127.0.0.1:5000/products", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(form),
    });
    setForm({ name: "", category: "", stock: 0, reorder_point: 1 });
    fetchProducts();
  };

  useEffect(() => {
    fetchProducts();
  }, []);

  return (
    <div style={{ margin: "20px" }}>
      <h2>Products</h2>
      <table border="1" cellPadding="5">
        <thead>
          <tr>
            <th>ID</th><th>Name</th><th>Category</th>
            <th>Stock</th><th>Reorder Point</th><th>Low Stock</th>
          </tr>
        </thead>
        <tbody>
          {products.map((p) => (
            <tr key={p.id}>
              <td>{p.id}</td>
              <td>{p.name}</td>
              <td>{p.category}</td>
              <td>{p.stock}</td>
              <td>{p.reorder_point}</td>
              <td>{p.low_stock ? "⚠️ Yes" : "OK"}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {role === "Admin" && (
        <div style={{ marginTop: "20px" }}>
          <h3>Add Product</h3>
          <form onSubmit={addProduct}>
            <input
              placeholder="Name"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              required
            />{" "}
            <input
              placeholder="Category"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
            />{" "}
            <input
              type="number"
              placeholder="Stock"
              value={form.stock}
              onChange={(e) => setForm({ ...form, stock: +e.target.value })}
            />{" "}
            <input
              type="number"
              placeholder="Reorder Point"
              value={form.reorder_point}
              onChange={(e) =>
                setForm({ ...form, reorder_point: +e.target.value })
              }
            />{" "}
            <button type="submit">Add</button>
          </form>
        </div>
      )}
    </div>
  );
}

export default Products;
