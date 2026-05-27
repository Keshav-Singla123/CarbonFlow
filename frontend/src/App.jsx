import { NavLink, Route, Routes } from "react-router-dom";

import BatchDetail from "./pages/BatchDetail.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Review from "./pages/Review.jsx";
import Upload from "./pages/Upload.jsx";

const navItems = [
  { to: "/", label: "Dashboard" },
  { to: "/upload", label: "Upload" },
  { to: "/review", label: "Review" },
];

export default function App() {
  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-4 sm:flex-row sm:items-center sm:justify-between lg:px-8">
          <div>
            <h1 className="text-xl font-semibold text-ink">Breathe ESG Ingestor</h1>
            <p className="text-sm text-slate-500">Carbon activity data ingestion and analyst review</p>
          </div>
          <nav className="flex gap-2">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `rounded-md px-3 py-2 text-sm font-medium ${
                    isActive
                      ? "bg-forest text-white"
                      : "text-slate-600 hover:bg-slate-100 hover:text-ink"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6 lg:px-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/review" element={<Review />} />
          <Route path="/batches/:id" element={<BatchDetail />} />
        </Routes>
      </main>
    </div>
  );
}
