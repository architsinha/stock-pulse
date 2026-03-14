from typing import Iterable, List

from ..models import Alert, DailySnapshot


def build_daily_report_html(
    snapshots: Iterable[DailySnapshot], alerts: Iterable[Alert]
) -> str:
    rows: List[str] = []
    for s in snapshots:
        rows.append(
            f"""
        <tr>
          <td>{s.ticker.symbol}</td>
          <td>{s.close_price:.2f}</td>
          <td>{s.high_52w:.2f}</td>
          <td>{s.low_52w:.2f}</td>
          <td>{s.pct_change_vs_prev_close:.2f}%</td>
          <td>{s.pct_change_vs_6m:.2f}%</td>
        </tr>
        """
        )

    alerts_items: List[str] = []
    for a in alerts:
        alerts_items.append(
            f"<li>{a.snapshot.ticker.symbol}: {a.type} "
            f"({a.actual_value:.2f}% vs threshold {a.threshold}%)</li>"
        )

    alerts_html = "".join(alerts_items) or "<li>No alerts today.</li>"

    table_rows = "\n".join(rows)

    return f"""
    <html>
      <body>
        <h2>Daily Stock Report</h2>
        <table border="1" cellpadding="4" cellspacing="0">
          <tr>
            <th>Symbol</th>
            <th>Close</th>
            <th>52W High</th>
            <th>52W Low</th>
            <th>% vs Prev Close</th>
            <th>% vs 6M</th>
          </tr>
          {table_rows}
        </table>
        <h3>Alerts</h3>
        <ul>{alerts_html}</ul>
      </body>
    </html>
    """

