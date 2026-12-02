import type { ButtonHTMLAttributes } from 'react'

export function Button({ className = '', type = 'button', ...props }: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button
      type={type}
      className={`min-h-11 rounded border border-gray-400 bg-gray-100 px-4 py-2 disabled:opacity-40 ${className}`}
      {...props}
    />
  )
}
