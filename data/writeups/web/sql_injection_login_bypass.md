# SQL injection login bypass

The login form built its query by string concatenation. A union payload in the username field showed the column count, and sqlmap dumped the users table. Logged in as admin with Burp Suite replaying the request.
