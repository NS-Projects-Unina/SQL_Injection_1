##SQL INJECTION

Il progetto presentato riguarda un Webserver sql sviluppato su un docker container. 
La parte relativa al backend è stata sviluppata mediante il framework Flask.
Il webserver si presenta in 2 versioni, una "vulnerabile" in ascolto sulla porta 5174 e l'altra "non vulnerabile" sulla porta 5173.
La versione vulnerabile presenta un webserver affetto da vulnerabilità di SQL INJECTION, con dati sensibili in chiaro e senza alcun approccio di network security.
La versione non vulnerabile utilizza prepared statement per contrastare SQL INJECTION, dati sensibili crittati, meccanismo di IP logging e filtering mediante nginx, 
al quale applichiamo TLS mediante HTTPS, creando ad hoc certificato e chiave del server per garantire comunicazioni sicure e crittografate.
