export default function ProgressSteps({ total, current, labels }) {
  return (
    <div className="w-full">
      <div className="flex items-center gap-2">
        {Array.from({ length: total }).map((_, i) => (
          <div
            key={i}
            className={`h-1.5 flex-1 rounded-full transition-colors duration-300 ${
              i <= current ? "bg-turmeric-500" : "bg-shield-100"
            }`}
          />
        ))}
      </div>
      {labels && (
        <p className="mt-3 text-sm font-semibold text-shield-700">
          Step {current + 1} of {total} · {labels[current]}
        </p>
      )}
    </div>
  );
}
