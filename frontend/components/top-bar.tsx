"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { useEffect, useState } from "react"
import { useStore } from "@/lib/store"
import { DEMO_MODE } from "@/lib/mock-data"

const NAV = [
  { label: "Overview",   href: "/" },
  { label: "Chat",       href: "/chat" },
  { label: "Orders",     href: "/orders" },
  { label: "Tickets",    href: "/tickets" },
  { label: "Monitoring", href: "/monitoring" },
  { label: "Analytics",  href: "/analytics" },
  { label: "Learning",   href: "/agent-refinements" },
]

export function TopBar() {
  const pathname = usePathname()
  const { theme, setTheme, initFromStorage } = useStore()
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    initFromStorage()
    setMounted(true)
  }, [initFromStorage])

  const toggleTheme = () => setTheme(theme === "light" ? "dark" : "light")

  return (
    <header className="ws-topbar">
      {/* Brand */}
      <div className="ws-brand">
        <div className="ws-mark">C</div>
        <span className="ws-brand-name">CustoFlow</span>
      </div>

      {/* Nav pills */}
      <nav className="ws-nav">
        {NAV.map(({ label, href }) => {
          const isActive = href === "/" ? pathname === "/" : pathname.startsWith(href)
          return (
            <Link key={href} href={href} className={isActive ? "active" : ""}>
              {label}
            </Link>
          )
        })}
      </nav>

      <div style={{ flex: 1 }} />

      {DEMO_MODE && <span className="ws-demo-badge" title="Dashboards show sample data">Demo data</span>}

      {/* Theme toggle */}
      {mounted && (
        <button
          className="ws-icbtn"
          onClick={toggleTheme}
          title="Toggle theme"
          aria-label="Toggle dark mode"
        >
          {theme === "light" ? "☾" : "☀"}
        </button>
      )}

    </header>
  )
}
