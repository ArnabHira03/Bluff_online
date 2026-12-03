export function RankCard({ rank }: { rank: number }) {
  const ink = rank <= 3 ? 'text-ink' : 'text-navy'
  const corner = rank === 1 ? 'text-pip' : ink
  return (
    <span className={`relative flex aspect-[5/7] w-8 shrink-0 items-center justify-center rounded-[6px] bg-face pt-1.5 pl-1 shadow-card ${ink}`}>
      <span className={`index absolute top-1 left-1.5 text-[10px] leading-none ${corner}`} aria-hidden="true">
        {rank}
      </span>
      <span data-stat="rank" className="index text-[19px] leading-none">
        {rank}
      </span>
    </span>
  )
}

export function PlaceCard({ label, first }: { label: string; first: boolean }) {
  const [, number = label, suffix = ''] = /^(\d+)(\D*)$/.exec(label) ?? []
  return (
    <span className={`relative block aspect-[5/7] w-7 shrink-0 rounded-[5px] bg-face shadow-card ${first ? 'text-pip' : 'text-navy'}`}>
      <span className="index absolute top-1 left-1 text-[15px] leading-none">
        {number}
        <span className="text-[9px]">{suffix}</span>
      </span>
    </span>
  )
}

export function UnplacedCard() {
  return <span className="block aspect-[5/7] w-7 shrink-0 rounded-[5px] border-[1.5px] border-dashed border-navy/35" aria-hidden="true" />
}

export function LeaverCard() {
  return (
    <span className="block aspect-[5/7] w-7 shrink-0 rounded-[5px] bg-stock p-[3px] shadow-card" aria-hidden="true">
      <span className="back-pattern block h-full rounded-[2px] border border-navy" />
    </span>
  )
}
