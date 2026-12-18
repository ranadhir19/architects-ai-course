# Lesson 3.04 starter

Implement the two contracts in mcp_server.py: validate_arguments (the full strict schema — required arguments, exact types with a boolean never counting as an integer, no additional properties, enum membership, string length, numeric range) and _execute (create, append, set status, read, with protocol errors — never mutations — for duplicate or missing threads), as specified in the module docstring and the TODO contracts. The protocol handling, the tool schemas, the auditing client, the valid workflow and the adversarial call pack are given.
