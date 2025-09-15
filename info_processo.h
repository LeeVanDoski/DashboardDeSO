 //definicao
 //da
 //estrutura
 //info_processo

#ifndef	INFO_PROCESSO_H
#define INFO_PROCESSO_H
//a grosso modo, é uma lista encadeada com informações do processo, se é o melhor jeito, n sei
typedef struct processo{
    char *PID;
    char *nome;
    char *status;//(suspenso ativo etc)
    char *kthread;//threads do sistema operacional
    char *thread; //threads do aplicativo
    char *vmsize;//memoria total do processo
    char *vmrss;//memoria na ram
    char *vmswap;//memoria na area de swap
    char *user;//usuario dono do processo
    char *vmdata;//quantidade na parte data
    char *vmstk;//stack
    char *vmexe;//executavel
    char *vmpte;//para paginas
    char *vmlib;//lib
    long utime;
    long stime;
    long cutime;
    long cstime;
    long starttime;
    struct processo *prox;
}Processo;

typedef struct global{
    int cpu_global[8];//[0]user,[1]nice,[2]system,[3]idle,[4]iowait,[5]irq,[6]softirq,[7]steal
    int cpu_s[16][8];//um para cada cpu
    char *mem_tot;
    float uptime;
    long ticks;
}Sistema;

Sistema* testesistema();
Processo* testeprocesso();
Processo *cria_info_processo();
Sistema *cria_sistema();
void lista_info(Processo *p);
void lista_sist(Sistema *s);

// Adicione ao final de info_processo.h
void libera_processos(Processo *p);
void libera_sistema(Sistema *s);

#endif



