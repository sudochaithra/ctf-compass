# IDOR on invoices

Invoice numbers were sequential and the server never checked ownership. Iterating ids in Burp Suite Intruder exposed every customer invoice, a classic idor with broken access control.
