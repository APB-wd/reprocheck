import ReactECharts from 'echarts-for-react'
import type { AuditScore, AuditStatus } from '../../api/client'
import { STATUS_COLOR_VARS, STATUS_META, STATUS_ORDER, readColorToken } from '../../constants/status'
import ChartCard from './ChartCard'

interface ScoreChartsProps {
  score: AuditScore | null
  loading: boolean
  error: string
}

function statusColor(status: AuditStatus): string {
  return readColorToken(STATUS_COLOR_VARS[status])
}

export default function ScoreCharts({ score, loading, error }: ScoreChartsProps) {
  const data = !loading && error === '' ? score : null
  const emptyText = loading ? '评分加载中…' : error || '暂无评分数据'

  const ink = readColorToken('--color-ink')
  const muted = readColorToken('--color-ink-muted')
  const line = readColorToken('--color-line')
  const primary = readColorToken('--color-primary')

  const ringOption =
    data !== null && !data.insufficient && data.total !== null
      ? {
          animation: false,
          title: {
            text: `${data.total}%`,
            subtext: '信息完整度',
            left: 'center',
            top: 'center',
            textStyle: { fontSize: 26, fontWeight: 700, color: ink },
            subtextStyle: { fontSize: 12, color: muted },
          },
          series: [
            {
              type: 'pie',
              radius: ['66%', '86%'],
              center: ['50%', '50%'],
              startAngle: 90,
              silent: true,
              label: { show: false },
              labelLine: { show: false },
              emphasis: { disabled: true },
              data: [
                { value: data.total, itemStyle: { color: primary } },
                { value: Math.max(0, 100 - data.total), itemStyle: { color: line } },
              ],
            },
          ],
        }
      : null

  const radarPoints =
    data !== null && !data.insufficient ? data.dimensions.filter((item) => item.score !== null) : []

  const radarOption =
    radarPoints.length > 0
      ? {
          animation: false,
          tooltip: { trigger: 'item' },
          radar: {
            indicator: radarPoints.map((item) => ({ name: item.label, max: 100 })),
            radius: '58%',
            center: ['50%', '54%'],
            axisName: { color: muted, fontSize: 11 },
            axisLine: { lineStyle: { color: line } },
            splitLine: { lineStyle: { color: line } },
            splitArea: { areaStyle: { color: ['transparent'] } },
          },
          series: [
            {
              type: 'radar',
              symbolSize: 4,
              data: [
                {
                  name: '维度得分',
                  value: radarPoints.map((item) => item.score ?? 0),
                  areaStyle: { color: primary, opacity: 0.16 },
                  lineStyle: { color: primary, width: 2 },
                  itemStyle: { color: primary },
                },
              ],
            },
          ],
        }
      : null

  const barOption =
    data !== null
      ? {
          animation: false,
          tooltip: { trigger: 'axis' },
          grid: { left: 8, right: 8, top: 24, bottom: 8, containLabel: true },
          xAxis: {
            type: 'category',
            data: STATUS_ORDER.map((status) => STATUS_META[status].label),
            axisTick: { show: false },
            axisLine: { lineStyle: { color: line } },
            axisLabel: { color: muted, fontSize: 11 },
          },
          yAxis: {
            type: 'value',
            minInterval: 1,
            axisLabel: { color: muted, fontSize: 10 },
            splitLine: { lineStyle: { color: line } },
          },
          series: [
            {
              type: 'bar',
              barWidth: '42%',
              label: { show: true, position: 'top', color: muted, fontSize: 10 },
              data: STATUS_ORDER.map((status) => ({
                value: data.counts[status],
                itemStyle: { color: statusColor(status), borderRadius: [4, 4, 0, 0] },
              })),
            },
          ],
        }
      : null

  const chartStyle = { height: '100%', width: '100%' }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <ChartCard
          title="信息完整度"
          description="按条目重要度与状态加权计算"
          heightClass="h-56"
          empty={ringOption === null}
          emptyText={emptyText}
          emptyContent={
            data !== null && data.insufficient ? (
              <div className="flex h-full flex-col items-center justify-center gap-2 text-center">
                <div className="flex h-28 w-28 items-center justify-center rounded-full border-8 border-line">
                  <span className="text-body text-ink-muted">数据不足</span>
                </div>
                <p className="text-caption text-ink-muted">有效评估项不足 3 个，暂不输出百分比。</p>
              </div>
            ) : undefined
          }
        >
          {ringOption !== null ? <ReactECharts option={ringOption} style={chartStyle} /> : null}
        </ChartCard>

        <ChartCard
          title="五维得分"
          description="无有效条目的维度不显示"
          heightClass="h-64"
          empty={radarOption === null}
          emptyText={data !== null && data.insufficient ? '数据不足，暂不输出维度分数' : emptyText}
        >
          {radarOption !== null ? <ReactECharts option={radarOption} style={chartStyle} /> : null}
        </ChartCard>
      </div>

      <ChartCard
        title="状态分布"
        description="四类状态的真实条目数"
        heightClass="h-48"
        empty={barOption === null}
        emptyText={emptyText}
      >
        {barOption !== null ? <ReactECharts option={barOption} style={chartStyle} /> : null}
      </ChartCard>
    </div>
  )
}
