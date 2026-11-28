const et = {
  integerRequired: 'Sisesta täisarv ≥ 0',
  numberRequired: 'Sisesta arv ≥ 0',
  upTo: 'Kuni {max} {unit}',
  serverCap: 'Serveri ülempiir on {cap}',
  saveFailed: 'Salvestamine ebaõnnestus',
  title: 'Limiidid',
  intro: 'Kehtib väiksem: sinu limiit või serveri ülempiir. Tõstmine küsib parooli, langetamine mitte.',
  cap: ' · ülempiir {cap}',
  password: 'Parool',
  passwordHint: 'Limiidi tõstmine nõuab parooli',
  savedAt: 'Salvestatud {time}',
  pcs: 'tk',
}

const en: typeof et = {
  integerRequired: 'Enter a whole number ≥ 0',
  numberRequired: 'Enter a number ≥ 0',
  upTo: 'Up to {max} {unit}',
  serverCap: 'The server cap is {cap}',
  saveFailed: 'Saving failed',
  title: 'Limits',
  intro: 'The lower one applies: your limit or the server cap. Raising asks for your password, lowering does not.',
  cap: ' · cap {cap}',
  password: 'Password',
  passwordHint: 'Raising a limit requires your password',
  savedAt: 'Saved {time}',
  pcs: 'pcs',
}

export default { et, en }
