const et = {
  loadFailed: 'Orderite laadimine ebaõnnestus',
  refreshFailed: 'Orderite värskendamine IBKR-ist ebaõnnestus',
  title: 'Orderid',
  intro: 'Kinnitatud ostud paper-kontol. Olek uueneb, kui vajutad "Värskenda IBKR-ist".',
  introLive: 'Kinnitatud ostud päris kontol. Olek uueneb, kui vajutad "Värskenda IBKR-ist".',
  refreshing: 'Värskendan…',
  refresh: 'Värskenda IBKR-ist',
  empty: 'Ordereid ei ole. Kinnita ettepanek sakis "Ettepanekud".',
  time: 'Aeg',
  state: 'Olek',
  trade: 'Tehing',
  filled: 'Täitunud',
  amount: 'Summa',
  note: 'Märkus',
  tradeText: '{symbol} · {quantity} tk kuni {price}',
}

const en: typeof et = {
  loadFailed: 'Failed to load orders',
  refreshFailed: 'Failed to refresh orders from IBKR',
  title: 'Orders',
  intro: 'Confirmed purchases on the paper account. The status updates when you press "Refresh from IBKR".',
  introLive: 'Confirmed purchases on your live account. The status updates when you press "Refresh from IBKR".',
  refreshing: 'Refreshing…',
  refresh: 'Refresh from IBKR',
  empty: 'No orders. Confirm a proposal in the "Proposals" tab.',
  time: 'Time',
  state: 'Status',
  trade: 'Trade',
  filled: 'Filled',
  amount: 'Amount',
  note: 'Note',
  tradeText: '{symbol} · {quantity} pcs up to {price}',
}

export default { et, en }
