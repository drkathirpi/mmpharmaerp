# MM Pharma Android app

A small Android app (Capacitor) that talks to your ERPNext over its normal REST API. No server changes needed.

Screens: Home (sales, to-collect, overdue, stock value, expiring/expired), Stock (search by item / salt / company, batches with expiry and MRP, selling rates), Parties (outstanding and overdue, unpaid bills, call, new order), New order (saves a draft Sales Order with the rate ERPNext gives), Expiry (expired / 30-180 days, from the "Expiry Register" report).

Install and update: from the private store app on the VPS (Dr. Kathiravan's apps, https://apps.drkathiravan.uk).

Build: GitHub Actions builds an unsigned APK on every change under `android/` (see .github/workflows/android.yml) and attaches it to a pre-release. It cannot be installed as it is.

Release: on the VPS, run `/opt/mmpharma-app/release.sh`. It downloads the newest build, signs it with `/root/android-keys/mmpharma-release.jks` and puts it in the store. Never replace that key and never put it in git: phones refuse an update signed with another key.
