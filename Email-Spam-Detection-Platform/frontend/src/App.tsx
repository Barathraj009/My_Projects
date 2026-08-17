import { Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Analyze from "./pages/Analyze";
import Results from "./pages/Results";
import History from "./pages/History";
import HistoryDetail from "./pages/HistoryDetail";
import Model from "./pages/Model";

export default function App() {
  return (
    <div className="min-h-screen bg-paper">
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/analyze" element={<Analyze />} />
          <Route path="/results" element={<Results />} />
          <Route path="/history" element={<History />} />
          <Route path="/history/:id" element={<HistoryDetail />} />
          <Route path="/model" element={<Model />} />
        </Routes>
      </main>
      <footer className="border-t border-ink-100 py-8">
        <p className="mx-auto max-w-6xl px-4 text-center font-mono text-xs text-ink-300 sm:px-6">
          MailGuard — NLP + ML email spam detector. Processed locally, not a complete security solution.
        </p>
      </footer>
    </div>
  );
}
