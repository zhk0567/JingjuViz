/** 赛题报告 markdown（仅 ## 标题与段落） */
export function MarkdownReport({ text }: { text: string }) {
  const blocks = text.trim().split(/\n\n+/);
  return (
    <div className="report-body">
      {blocks.map((block, i) => {
        const line = block.trim();
        if (line.startsWith('## ')) {
          return <h3 key={i}>{line.slice(3)}</h3>;
        }
        return <p key={i}>{line}</p>;
      })}
    </div>
  );
}
