import { useState } from 'react'
import DisclaimerBar from '../components/report/DisclaimerBar'
import EvidenceDialog from '../components/report/EvidenceDialog'
import ItemTable from '../components/report/ItemTable'
import QuestionList from '../components/report/QuestionList'
import ReportOverview from '../components/report/ReportOverview'

export default function ReportPage() {
  const [evidenceOpen, setEvidenceOpen] = useState(false)

  return (
    <>
      <div className="mx-auto w-full max-w-page px-4 pb-28 pt-6 sm:px-6 sm:pt-8">
        <section className="rounded-card border border-line bg-surface p-4 shadow-soft sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="min-w-0">
              <h1 className="text-title text-ink break-words">未命名审计</h1>
              <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1.5 text-caption text-ink-muted">
                <span className="rounded-control border border-line px-2 py-0.5">未选择领域</span>
                <span>审计时间 —</span>
              </div>
            </div>
            <span className="rounded-full border border-line bg-canvas px-2.5 py-1 text-caption text-ink-muted">
              暂无数据
            </span>
          </div>
        </section>

        <ReportOverview />
        <ItemTable onPreviewEvidence={() => setEvidenceOpen(true)} />
        <QuestionList />
      </div>

      <EvidenceDialog open={evidenceOpen} onClose={() => setEvidenceOpen(false)} />
      <DisclaimerBar />
    </>
  )
}
