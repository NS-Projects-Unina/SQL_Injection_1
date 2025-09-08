## SQL INJECTION

Il progetto presentato riguarda un **Webserver SQL** sviluppato su un **docker container**.  
La parte relativa al backend è stata sviluppata mediante il framework **Flask**.  

Il webserver si presenta in 2 versioni:  

- **Versione vulnerabile** (porta `5174`):  
  - Affetta da vulnerabilità di **SQL Injection**  
  - Dati sensibili in chiaro  
  - Nessun approccio di network security  

- **Versione non vulnerabile** (porta `5173`):  
  - Utilizza **prepared statement** per contrastare SQL Injection  
  - Dati sensibili **crittati**  
  - Meccanismo di **IP logging e filtering** mediante **Nginx**  
  - Comunicazioni sicure via **HTTPS**, con certificato e chiave del server generati ad hoc  
