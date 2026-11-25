export default function DisclaimerBar() {
  return (
    <footer className="fixed inset-x-0 bottom-0 z-20 border-t border-line bg-surface">
      <p className="mx-auto max-w-page px-4 py-3 text-caption text-ink-muted sm:px-6">
        本评分仅反映当前输入材料中的复现信息完整程度，不代表实际实验复现成功的概率。最终判断由研究者完成。
      </p>
    </footer>
  )
}
