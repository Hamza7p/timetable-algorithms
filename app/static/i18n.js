"use strict";
let I18N = {};
const I18N_READY = fetch("localization.json")
  .then(response => {
    if (!response.ok) throw new Error(`Failed to load translations (${response.status})`);
    return response.json();
  })
  .then(catalog => { I18N = catalog; });
