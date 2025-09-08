## SQL INJECTION

Il progetto presentato riguarda un **Webserver SQL** sviluppato su un **docker container**.  
La parte relativa al backend è stata sviluppata mediante il framework **Flask**.  

Il webserver si presenta in 2 versioni:  

- La **Versione vulnerabile** è in ascolto sulla porta 5174 ed è affetta da vulnerabilità di SQL INJECTION. Presenta inoltre dei dati sensibili in chiaro e non applica nessun approccio alla network security.  

- La **Versione non vulnerabile** è invece in ascolto sulla porta 5173 ed utilizza i **prepared statement** per contrastare SQL INJECTION.
  Inoltre i dati sensibili sono crittati e presenta un meccanisco di IP Logging e Filtering. Vengono generati inoltre, mediante openSSL, certificato e chiave utilizzati per applicare TLS alla comunicazione con        nginx, mediante HTTPS.

