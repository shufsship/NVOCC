# CEISA 4.0 knowledge base (for the agent)

Sources: DJBC "User Manual Portal CEISA 4.0" (usermanualceisa40.gitbook.io/portal-ceisa40), DJBC service standards (KEP-168/BC/2021, KEP-185/BC/2022), PER-38/BC/2017 as amended by PER-17/BC/2019, PMK-219/PMK.04/2019, and SHUFS / Premier Line Shipping's own experience (Dec 2026).
The manual does not list every field. Where it says "isi field yang tersedia", read the live form (read_page) and map from the B/L data. Never guess a field's meaning; ask.

---

## 1. Where things are in the portal (portal.beacukai.go.id)

| Menu | Sub-menu | Used for |
|---|---|---|
| Manifes Online | Manifes Pengangkut | Shipping line / agent: RKSP (BC 1.0), Inward (BC 1.1), Outward (BC 1.1) |
| Manifes Online | NVOCC | NVOCC house B/L data, merged into the carrier's manifest |
| Manifes Online | Permohonan Kontainer Kosong | Empty container release request |
| Manifes Online | Monitoring | Track vessel, containers, B/Ls (read only) |
| Perizinan / Perijinan Prinsip | Rekam Izin, Browse Izin | Customs registration permits (Pengangkut, PPJK, FTZ) |
| Cabut dan Blokir Izin | Permohonan Pencabutan Akses | Unblock or revoke access |
| User Management | Apps Manager / User Manager Admin | Admin assigns Role and Akses Role to users |
| CEISA Connect | Pengajuan Layanan, Riwayat Pengajuan, Approval | Service requests to a specific customs office |

If "NVOCC" is missing under Manifes Online, the account does not have the carrier/NVOCC access yet (see section 7). Do not try to work around it.

---

## 2. NVOCC filing (Manifes Online -> NVOCC)

1. Browse Data NVOCC page. Buttons: **Pembuatan Dokumen Baru** (new) and **Restore data** (restore a saved backup).
2. **Pembuatan Dokumen Baru** -> initial form "Pembuatan Dokumen NVOCC Baru" (checked live on the SHUFS account, Dec 2026) -> **Proses**:
   - **Pelabuhan / Ports**: search by name or UN/LOCODE. Tanjung Priok = **IDTPP - Tanjung Priok** (also IDCTO - New Priok Port for the NPCT1 terminal); Soekarno-Hatta = **IDCGK - Cengkareng / Soekarno Hatta**.
   - **Jenis Manifes / Types of Manifests**: Inward (BC 1.1) - Sea, Outward (BC 1.1) - Sea, Inward (BC 1.1) - Air, Outward (BC 1.1) - Air.
   - **Jenis Moda / Mode Type**: filled from the manifest type.
   - Cancel closes the form without saving.
3. Document form: fill the **header** -> **Simpan**.
4. Action **Detail** -> Bill Of Lading page -> **Tambah Data BL**.
5. B/L form: fill the fields, including **container number** and **seri**. Each extra container: **Tambah Container Baru**.
6. When complete -> **Simpan**. Status becomes **ready**.
7. Send: action **Kirim Data** -> pop-up **Yes** -> notification that the data was moved ("berhasil dipindahkan"). ONLY after the user's explicit yes.
8. Other actions on a document:
   - **Riwayat**: history and customs responses (BC 1.1 number/date for inward). Close with OK.
   - **Cetak.PDF**: print the NVOCC document.
   - **Export XML** (pop-up YA): downloads XML.
   - **Back-Up** (pop-up YA): downloads an Excel backup. Use **Restore data** to load it again.
   - **Ajukan Redress**: choose the redress type -> **Proses**. Corrections after sending. Needs user approval.
9. Same screens for Inward and Outward and for sea and air; the direction is chosen on the initial form.

Merge rule (KEP-168 service standard): the NVOCC's inward data is merged into the carrier's inward manifest for the same vessel; the system gives the BC 1.1 number and date automatically when the data matches. A mismatch (master B/L, vessel, voyage, containers) is the usual cause of rejection.

---

## 3. Carrier manifest (Manifes Online -> Manifes Pengangkut) - for reference

Used by the shipping line / agent, not the NVOCC, but the NVOCC data must match it.

- **RKSP (BC 1.0)**: Pembuatan Dokumen -> initial form -> Proses -> data umum RKSP -> Simpan -> fix validation messages -> tab **Petikemas** (Tambah Petikemas) -> tab **Bill Of Lading** (Tambah Data BL / Tarik Data / Perbaharui data) -> tab **Lampiran** (Click to Upload) -> status Ready -> Kirim data -> status **BC10**.
- **Inward (BC 1.1)**: as RKSP, but on data umum choose the **RKSP** document it belongs to. After Kirim Data: Ready -> **BC1.1**.
- **Outward (BC 1.1)**: Pembuatan Dokumen -> data umum Outward -> Simpan -> Petikemas (Tambah Peti Kemas) -> Bill Of Lading (Tambah Data BL / Tarik Data) -> Lampiran -> Kirim Data.
- Restore: "Restore data" -> type **Format Excel Lama** -> Upload.
- Actions: **lihat**, **Back-Up**, **Gabung Data** (Draft/Ready only), **Riwayat**, **Cetak PDF**, **Export XML**, **Ajukan Redress** (status BC10 / BC11), **Pecah Pos** (Draft/Ready only; upload a file).
- Redress: Ajukan Redress -> type -> Proses -> tab Petikemas -> **Rubah** (Outward: **Edit**) -> Simpan -> "Data Berhasil Disimpan".

Statuses: **Draft** (not final) -> **Ready** (can send) -> **BC10** (RKSP sent) / **BC1.1** or **BC11** (manifest registered). Redress only after BC10/BC11.

---

## 4. Rules from the regulations (summarised)

- Outward manifest: must be submitted at the latest **before the vessel departs**; itemised in posts and grouped by category (export, transshipment, etc.); data must be complete and correct.
- Transshipment cargo in an outward manifest references the inward manifest: at least the BC 1.1 registration number and date and the post/sub-post.
- Inward manifest data includes, among others: consignee's NPWP where the consignee must have one, the **kelompok pos** (post group), number and weight of packages (or quantity for bulk), and HS code (at least the first digits) for the goods description.
- Empty containers: their release (Permohonan Pengeluaran Kontainer Kosong) is only possible if they were declared in the inward manifest under post group **08 - Empty Container**.
- Corrections to BC 1.1 go through redress; some need the head of office's approval.

---

## 5. Empty container release (Manifes Online -> Permohonan Kontainer Kosong)

Filed by the carrier. Pembuatan Dokumen Baru -> fill the form -> **Generate List Nomor Pos** -> choose the post (Lihat for details) -> tab **Lampiran**: fill, **upload file** -> **Proses**. History: action Cetak Respon -> **Riwayat**.

---

## 6. Monitoring (Manifes Online -> Monitoring)

- Tab **Data umum**: search by **Nama sarana pengangkut** -> Cari -> route on map + general data.
- Tab **Petikemas**: container number -> **Cari Container**.
- Tab **Bill Of Lading**: search by B/L.
Use it to check that the carrier's manifest exists and the master B/L / containers match before filing NVOCC data.

---

## 7. Access, registration and roles

- Account creation: login page -> **Daftar** -> NITKU, full name, company WhatsApp, email, username, password -> WhatsApp OTP + email activation. Log in on the **Company/Business** tab.
- Carrier permit: Perijinan Prinsip -> **Rekam Izin** -> izin operasional **Pengangkut** -> **Tambah Izin** -> jenis pengangkut: Operator Sarana Pengangkut, Kuasa Operator Sarana Pengangkut (Shipping Agent / Ground Handling), **NVOCC**, Penyelenggara POS, Pengangkut Lainnya -> fill, **Browse File** -> **Kirim**. Track: Jenis Kegiatan = Pengangkut -> Cari -> (three dots) -> **Riwayat** -> "Status dan Respon". Result: approval **RK-2** or rejection **RK-3**.
- "Tidak Bisa Tambah Izin Ini" when adding a Pengangkut permit = the account already has one (check Browse Izin).
- PPJK permit: Rekam Izin -> izin operasional PPJK -> tambah data -> **Ahli Kepabeanan** form -> Simpan -> company address via "Pilih lokasi" -> Draft or Kirim -> Ya. Needs an employee with an Ahli Kepabeanan certificate (certificate, KTP, employment letter from the PPJK, statement of not working for another PPJK). A PPJK without an Ahli Kepabeanan can be blocked.
- Company data notice: if the company name/address differs from the tax office (NPWP/NIB) data, the portal shows a notice to update company data.
- Roles: the company admin uses **Apps Manager** / User Manager Admin -> Edit User -> **Role** (e.g. Admin Portal, User Portal Umum) and **Akses Role** (MANIFES, BC 2.0, BC 3.0, ...), **Tanggal Expired**, No HP. The NVOCC capability itself is switched on by customs after the carrier permit is approved; it is not a box the admin can tick.
- Expiry: a user whose Tanggal Expired has passed is logged out / blocked. Check it when logins fail.
- Unblock / revoke: Cabut dan Blokir Izin -> Permohonan Pencabutan Akses -> "Ajukan Permohonan Pembukaan Semua Blokir" (unblock) or Detail Blokir -> "Cabut Akses" (revoke) -> data pemohon -> upload -> Simpan -> tick the electronic statement -> Kirim.
- CEISA Connect (Pengajuan Layanan) lists services per office (e.g. 040300 KPU Tanjung Priok, 050100 KPU Soekarno-Hatta). Manifest services only appear once the account has the right access; with only general roles the Manifes category shows "No services found".

---

## 8. CEISA Care help desk (ceisacare.beacukai.go.id) - how it actually behaves

Learned from tickets AFFB21E1B9 and ADA3285CA3 (Dec 2026):
- Sign in with the email registered on the CEISA account (Google Connect or Email/WA OTP). The user signs in; the agent never types credentials.
- New ticket: **Rekam** -> Kantor Layanan (e.g. KPU TANJUNG PRIOK) -> Katalog Layanan -> Kategori Masalah -> Uraian -> **Kirim Tiket**.
  - Access/role problems: Katalog **User - Pemberian Akun**, Kategori **Akun - Role**.
  - Other useful categories: Registrasi - Data perusahaan tidak sesuai atau belum update; Manifes Inward - NVOCC; Manifes Outward; Host to Host - Registrasi; Login - Akun terblokir.
- **No attachments on a new ticket.** Files can only be attached in a reply (Tindak Lanjut).
- Officers reply within about 4-5 hours in Jakarta office hours and usually **close** the ticket while asking for a document.
- To answer: open the ticket (detail-tiket page) -> Tindak Lanjut **Re-Submit** -> Uraian -> paperclip (ONE file: .pdf/.jpeg/.png/.txt) -> **Kirim**. Combine several documents into one PDF.
- **A ticket can be reopened only once.** After that only the rating form remains.
- **A new ticket cannot be created until the previous closed ticket is rated** (pop-up "silakan rating 1 tiket"). Ask the user for the rating; it is feedback in their name.
- Documents customs asked for to activate NVOCC access: the carrier permit approval letter (Persetujuan Registrasi Kepabeanan - Pengangkut, RK-2) and the company **NIB** sheet from OSS. Send both from the start.
- Status of tickets: home page "Tiket Belum Selesai" (open) and "Rating Penyelesaian Tiket" (closed, with time taken).

---

## 9. Host-to-host (API)

- CEISA 4.0 accepts data through the portal, Excel upload and the Open API (host-to-host). Any CEISA 4.0 account can use the API; register the connection via CEISA Care "Host to Host - Registrasi".
- Manifest API: send a stored document with `POST {API_URL}/v1/temp/pengangkut/kirim-data` (headers Beacukai-API-Key and Authentication token; body: nomor aju). A successful response says the data was moved and returns kodeKantor, nomorDaftar, tanggalDaftar, tanggalTiba / tanggalBerangkat.
- API documentation: ceisa40.gitbook.io/pia-ceisa40 (API Service Manifes).
