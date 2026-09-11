import { useRef, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import ShieldMark from "../components/ShieldMark";
import Button from "../components/Button";

const TIPS = [
  "Keep the leaf clearly visible and centered",
  "Avoid very dark or blurry images",
  "Hold the camera steady, close to the leaf",
];

export default function Scan() {
  const [image, setImage] = useState(null);
  const [file, setFile] = useState(null);
  const [demoOutcome] = useState("unhealthy");
  const cameraInput = useRef(null);
  const galleryInput = useRef(null);
  const navigate = useNavigate();

  function handleFile(e) {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setImage(URL.createObjectURL(f));
  }

  function goAnalyze() {
    navigate("/analyzing", {
      state: {
        imageUrl: image,
        fileName: file?.name,
      },
    });
  }

  return (
    <div className="flex min-h-screen flex-col bg-cotton-50">
      <header className="container-px flex items-center gap-3 py-5">
        <Link to="/dashboard" aria-label="Back to dashboard" className="flex h-10 w-10 items-center justify-center rounded-full hover:bg-shield-100">
          <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="#153A2B" strokeWidth="2"><path d="M15 19 8 12l7-7" strokeLinecap="round" strokeLinejoin="round" /></svg>
        </Link>
        <span className="font-display text-lg font-semibold text-shield-950">Scan your crop</span>
      </header>

      <main className="container-px flex-1 pb-10">
        <div className="mx-auto w-full max-w-md">
          <div className="aspect-square w-full overflow-hidden rounded-xl2 border-2 border-dashed border-shield-100 bg-shield-100/40">
            {image ? (
              <img src={image} alt="Selected cotton leaf" className="h-full w-full object-cover" />
            ) : (
              <div className="flex h-full flex-col items-center justify-center gap-3 p-6 text-center">
                <ShieldMark className="h-12 w-12 opacity-40" />
                <p className="text-sm font-medium text-shield-700/70">
                  Take a clear photo of the affected cotton leaf.
                </p>
              </div>
            )}
          </div>

          <div className="mt-5 grid grid-cols-2 gap-3">
            <Button variant="secondary" onClick={() => cameraInput.current.click()}>
              📷 Take Photo
            </Button>
            <Button variant="secondary" onClick={() => galleryInput.current.click()}>
              🖼 Upload
            </Button>
            <input ref={cameraInput} type="file" accept="image/*" capture="environment" className="hidden" onChange={handleFile} />
            <input ref={galleryInput} type="file" accept="image/*" className="hidden" onChange={handleFile} />
          </div>

          <div className="mt-6 rounded-xl2 border border-shield-100 bg-cotton-50 p-4">
            <p className="text-sm font-bold text-shield-900">Tips for a good scan</p>
            <ul className="mt-2 space-y-1.5">
              {TIPS.map((t) => (
                <li key={t} className="flex items-start gap-2 text-sm text-shield-800/80">
                  <span className="mt-0.5 text-shield-600">✔</span> {t}
                </li>
              ))}
            </ul>
          </div>

          <div className="mt-6 rounded-xl2 border border-shield-100 bg-shield-100/40 p-4">
            <p className="text-sm font-bold text-shield-900">
              🧠 Two-model analysis
            </p>

            <p className="mt-1 text-xs leading-relaxed text-shield-800/80">
              Your image will be analyzed by two AI models. Their predictions
              will be compared to give you a clearer result.
            </p>
          </div>

          <Button className="mt-6 w-full text-lg" disabled={!image} onClick={goAnalyze}>
            Analyze This Photo
          </Button>
        </div>
      </main>
    </div>
  );
}
