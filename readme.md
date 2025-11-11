🧾 Migración de Datos Financieros

Este proyecto tiene como finalidad transformar y validar los datos financieros de Rappi para identificar las transacciones válidas que pueden ser migradas a un ERP.

⚙️ Instrucciones de uso

Instalar las librerías requeridas

pip install -r requirements.txt


Ejecutar el script principal

python main.py


Verificar los resultados generados

📊 Datasets generados
🗂️ Dataset 1: Transform Records

Contiene las transacciones transformadas con la siguiente estructura de columnas:

Columna	Descripción
transaction_id	Identificador único de la transacción
transaction_date	Fecha de la transacción
account_number	Número de cuenta
account_name	Nombre de la cuenta
debit_amount	Valor del débito
credit_amount	Valor del crédito
is_valid_transaction	Indica si la transacción es válida
⚖️ Dataset 2: Validate Balances

Este dataset contiene las cuentas que no pueden ser migradas debido a que el débito y el crédito no cuadran.
Aunque las instrucciones mencionaban que existían 10 transaction_id con esta condición, tras la validación solo se encontró un transaction_id.

📈 Dataset 3: Generate Report

Este dataset muestra el saldo total por cada account_name de todas las transacciones válidas, ordenadas de mayor a menor.

🧠 Autor

Jonathan León Vargas
Proyecto: Migración de Datos Financieros para Rappi