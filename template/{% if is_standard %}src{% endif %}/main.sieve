# The script the mail server runs on each incoming message, as .config/sieve.toml's
# `active` names it.
# See RFC 5228 for the language: https://www.rfc-editor.org/rfc/rfc5228
require ["fileinto"];

# An example rule: file mail from this address into the Receipts folder.
if address :is "from" "receipts@example.com" {
    fileinto "Receipts";
}
