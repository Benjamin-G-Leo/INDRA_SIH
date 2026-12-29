import { describe, expect, it } from 'vitest'
import { render } from '@testing-library/react'
import { Donut } from './Charts'

describe('Donut', () => {
  it('draws a full ring when one source has every report', () => {
    const { container } = render(<Donut data={[['news_portal', 58]]} />)
    expect(container.querySelectorAll('circle')).toHaveLength(1)
    expect(container.querySelectorAll('path')).toHaveLength(0)
  })

  it('draws one slice per source otherwise', () => {
    const { container } = render(<Donut data={[['news_portal', 40], ['twitter_x', 18]]} />)
    expect(container.querySelectorAll('path')).toHaveLength(2)
  })
})
