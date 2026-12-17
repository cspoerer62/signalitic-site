# Relay tests 2026-12-16 (curl, POST https://formsubmit.co/ajax/carl@signalitic.net, JSON, Accept json, Referer https://signalitic.net/, -m 30)
All 7 POSTs: client hung the full 30 s, HTTP 000 (no response read). Check inbox for which arrived.
Preflight OPTIONS (Origin signalitic.net): 200 in 0.3 s, allows Content-Type/Accept, ACAO *. GET returns 405 in 0.3 s. So CORS/TLS are fine; only POST processing is slow.

| n | time CT | subject | what it is |
|---|---------|---------|-----------|
| 1 | 08:54:54 | RELAYTEST 1 full site payload no email | all 12 site rows (keys with "/" and ","), items value starts with "\n" and is multi-line, _subject, _replyto "", _template table, _captcha false, no email, no _autoresponse |
| 2 | 08:55:25 | RELAYTEST 2 full minus _replyto | LABEL IS WRONG: same as 1 (_replyto "" was still present). Duplicate of 1 |
| 3 | 08:56:06 | RELAYTEST 3 email+_replyto+_autoresponse | short keys + email, _replyto, email field, _autoresponse text |
| 4 | 08:56:06 | RELAYTEST 4 slash+comma keys only no _replyto | only "Solicitation / RFQ number" and "Items, part numbers and quantities" (leading \n), no _replyto |
| 5 | 08:56:06 | RELAYTEST 5 simple keys, _replyto empty | Reference, Items, _replyto "" |
| 6 | 08:56:06 | RELAYTEST 6 simple + Origin header | Note only, plus Origin: https://signalitic.net |
| 7 | 08:56:06 | RELAYTEST 7 control exact earlier simple | Reference, Items, no _replyto |
(3-7 were sent concurrently.)
Docs: no stated size limit for ajax; _replyto/_autoresponse need an email field; no per-Origin activation documented (activation is per target address, carl@ already active).
