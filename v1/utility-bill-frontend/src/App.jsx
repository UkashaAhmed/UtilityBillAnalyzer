import UploadBill from "./components/UploadBill";
import "./styles.css";

export default function App() {
  return (
    <div className="page">
      <header className="header">
        <div className="logo">Utility Bill Analyzer</div>
        <div className="sub">MVP — Upload & View Response</div>
      </header>
      <main className="container">
        <UploadBill />
      </main>
      <footer className="footer">
        <span>© {new Date().getFullYear()} Utility Bill Analyzer</span>
      </footer>
    </div>
  );
}
