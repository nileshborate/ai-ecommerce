// Development helper: shows which breakpoint is active right now.
// Pure CSS: each label is visible only between two breakpoints.
export function BreakpointBadge() {
  return (
    <div className="fixed right-3 bottom-20 z-50 md:bottom-3 rounded-full bg-ink px-3 py-1 font-mono text-xs font-bold text-white shadow-card">
      <span className="xs:hidden">base &lt;480</span>
      <span className="hidden xs:inline sm:hidden">xs ≥480</span>
      <span className="hidden sm:inline md:hidden">sm ≥640</span>
      <span className="hidden md:inline lg:hidden">md ≥768</span>
      <span className="hidden lg:inline xl:hidden">lg ≥1024</span>
      <span className="hidden xl:inline 2xl:hidden">xl ≥1280</span>
      <span className="hidden 2xl:inline">2xl ≥1536</span>
    </div>
  );
}
