export default function LoadingDots() {
  return (
    <div className="flex justify-start">
      <div className="bg-calamity-ai ai-bubble-glow border border-border rounded-2xl px-4 py-3">
        <div className="dot-pulse flex gap-1.5">
          <span className="w-2 h-2 rounded-full bg-primary inline-block" />
          <span className="w-2 h-2 rounded-full bg-primary inline-block" />
          <span className="w-2 h-2 rounded-full bg-primary inline-block" />
        </div>
      </div>
    </div>
  );
}
