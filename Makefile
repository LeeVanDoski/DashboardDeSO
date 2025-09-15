# Nome da biblioteca
LIB_NAME = libdashboard.so

# Compilador
CC = gcc

# Flags de compilação
CFLAGS = -Wall -fPIC
LDFLAGS = -shared

# Arquivos-fonte
SRC = coleta_info.c info_processo.c
OBJ = $(SRC:.c=.o)

# Binário opcional para testes em C
MAIN = dashboard
MAIN_SRC = main.c

.PHONY: all clean

all: $(LIB_NAME)

$(LIB_NAME): $(OBJ)
	$(CC) $(LDFLAGS) -o $@ $^

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

# Compila a main para testar sem Python (opcional)
$(MAIN): $(MAIN_SRC) $(OBJ)
	$(CC) -o $@ $^

clean:
	rm -f *.o $(LIB_NAME) $(MAIN)
