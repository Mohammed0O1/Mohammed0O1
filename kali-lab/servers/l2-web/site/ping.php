<?php
// أداة فحص الاتصال — ضعيفة عمداً: Command Injection
$host = $_GET['host'] ?? '127.0.0.1';
echo "<pre>"; system("ping -c 1 " . $host); echo "</pre>";
