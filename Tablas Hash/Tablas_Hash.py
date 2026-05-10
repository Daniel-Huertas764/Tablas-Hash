class Token:
    def __init__(self, clave, token, fila, columna):
        self.clave = clave
        self.token = token
        self.fila = fila
        self.columna = columna

class HashTable:
    def __init__(self, size=100):
        self.size = size
        self.table = [[] for _ in range(size)]  # Lista de listas para manejar colisiones
    
    def hash_function(self, key):
        """Función hash simple para generar índice"""
        # Convertir clave "fila,columna" a número
        parts = key.split(',')
        fila = int(parts[0])
        columna = int(parts[1])
        return (fila * 31 + columna) % self.size
    
    def insert(self, clave, token):
        """Insertar un token en la tabla hash"""
        index = self.hash_function(clave)
        
        # Verificar si la clave ya existe
        for item in self.table[index]:
            if item.clave == clave:
                return False
        
        # Insertar nuevo token
        self.table[index].append(Token(clave, token, 
                                      int(clave.split(',')[0]), 
                                      int(clave.split(',')[1])))
        return True
    
    def search(self, clave):
        """Buscar un token por su clave"""
        index = self.hash_function(clave)
        
        for item in self.table[index]:
            if item.clave == clave:
                return item.token
        return None
    
    def display(self):
        """Mostrar la tabla hash completa"""
        print("\n=== TABLA HASH ===")
        print(f"{'Índice':<8} {'Clave Hash':<12} {'Token':<15} {'Fila':<6} {'Columna':<8}")
        print("-" * 55)
        
        for i, bucket in enumerate(self.table):
            if bucket:
                for token_obj in bucket:
                    print(f"{i:<8} {token_obj.clave:<12} {token_obj.token:<15} {token_obj.fila:<6} {token_obj.columna:<8}")

class LexicalAnalyzer:
    def __init__(self):
        self.keywords = {'int', 'float', 'double', 'char', 'string', 'bool'}
        self.operators = {'=', '+', '-', '*', '/'}
        self.symbols = {';', '(', ')'}
        self.hash_table = HashTable()
        
    def is_number(self, token):
        """Verificar si un token es un número (entero o decimal)"""
        if not token:
            return False
        
        # Verificar si es número entero
        if token.isdigit():
            return True
        
        # Verificar si es número decimal
        if '.' in token:
            parts = token.split('.')
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                return True
        
        return False
    
    def is_identifier(self, token):
        """Verificar si un token es un identificador válido"""
        if not token or token[0].isdigit():
            return False
        return token.isalnum() and token not in self.keywords
    
    def analyze_line(self, line, fila):
        """Analizar una línea de código y extraer tokens"""
        columna = 0
        i = 0
        length = len(line)
        
        while i < length:
            char = line[i]
            
            # Saltar espacios
            if char == ' ':
                columna += 1
                i += 1
                continue
            
            # Procesar identificadores y palabras clave
            if char.isalpha() or char == '_':
                start_col = columna
                token = ''
                while i < length and (line[i].isalpha() or line[i].isdigit() or line[i] == '_'):
                    token += line[i]
                    i += 1
                    columna += 1
                
                # Determinar tipo de token
                if token in self.keywords:
                    token_type = token  # Palabra clave
                else:
                    token_type = token  # Identificador
                
                clave = f"{fila},{start_col}"
                self.hash_table.insert(clave, token_type)
                continue
            
            # Procesar números
            elif char.isdigit():
                start_col = columna
                token = ''
                is_decimal = False
                
                while i < length and (line[i].isdigit() or (line[i] == '.' and not is_decimal)):
                    if line[i] == '.':
                        is_decimal = True
                    token += line[i]
                    i += 1
                    columna += 1
                
                clave = f"{fila},{start_col}"
                self.hash_table.insert(clave, token)
                continue
            
            # Procesar operadores y símbolos individuales
            elif char in self.operators or char in self.symbols:
                start_col = columna
                token = char
                clave = f"{fila},{start_col}"
                self.hash_table.insert(clave, token)
                i += 1
                columna += 1
                continue
            
            # Carácter no reconocido
            else:
                i += 1
                columna += 1
    
    def process_code(self, code_lines):
        """Procesar múltiples líneas de código"""
        for fila, line in enumerate(code_lines):
            if line.strip():  # Procesar líneas no vacías
                self.analyze_line(line, fila)
    
    def display_tokens(self):
        """Mostrar todos los tokens en orden de aparición"""
        print("\n=== TOKENS ENCONTRADOS ===")
        print(f"{'Clave Hash':<12} {'Token':<15} {'Fila':<6} {'Columna':<8}")
        print("-" * 45)
        
        # Recopilar todos los tokens
        all_tokens = []
        for bucket in self.hash_table.table:
            for token_obj in bucket:
                all_tokens.append(token_obj)
        
        # Ordenar por fila y columna
        all_tokens.sort(key=lambda x: (x.fila, x.columna))
        
        for token_obj in all_tokens:
            print(f"{token_obj.clave:<12} {token_obj.token:<15} {token_obj.fila:<6} {token_obj.columna:<8}")

def main():
    print("=== ANALIZADOR LÉXICO CON TABLA HASH ===")
    print("Ingrese el código (línea por línea).")
    print("Escriba 'FIN' en una línea vacía para terminar.\n")
    
    code_lines = []
    line_num = 0
    
    while True:
        try:
            line = input(f"Línea {line_num}: ")
            if line.strip().upper() == 'FIN':
                break
            code_lines.append(line)
            line_num += 1
        except EOFError:
            break
    
    if not code_lines:
        print("No se ingresó código.")
        return
    
    print("\n" + "="*50)
    print("CÓDIGO INGRESADO:")
    for i, line in enumerate(code_lines):
        print(f"{i}: {line}")
    
    # Crear analizador y procesar código
    analyzer = LexicalAnalyzer()
    analyzer.process_code(code_lines)
    
    # Mostrar resultados
    analyzer.display_tokens()
    analyzer.hash_table.display()
    
    # Buscar tokens por clave
    print("\n=== BÚSQUEDA DE TOKENS ===")
    while True:
        buscar = input("\nIngrese clave hash para buscar (fila,columna) o 'salir': ")
        if buscar.lower() == 'salir':
            break
        
        token = analyzer.hash_table.search(buscar)
        if token:
            print(f"✓ Token encontrado en clave '{buscar}': '{token}'")
        else:
            print(f"✗ No se encontró token con clave '{buscar}'")
    
    # Mostrar estadísticas
    print("\n=== ESTADÍSTICAS ===")
    total_tokens = 0
    colisiones = 0
    
    for bucket in analyzer.hash_table.table:
        if len(bucket) > 1:
            colisiones += len(bucket) - 1
        total_tokens += len(bucket)
    
    print(f"Total de tokens: {total_tokens}")
    print(f"Colisiones detectadas: {colisiones}")
    print(f"Tamaño de tabla hash: {analyzer.hash_table.size}")

if __name__ == "__main__":
    main()
