
#include "info_processo.h"
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include <unistd.h>

Processo *cria_info_processo(){//aloca uma struct de processo de maneira segura
    Processo *p=(Processo *)malloc(sizeof(Processo));
    p->PID=NULL;
    p->nome=NULL;
    p->status=NULL;
    p->kthread=NULL;
    p->thread=NULL;
    p->vmsize=NULL;
    p->vmrss=NULL;
    p->vmswap=NULL;
    p->user=NULL;
    p->vmdata=NULL;
    p->vmstk=NULL;
    p->vmexe=NULL;
    p->vmpte=NULL;
    p->vmlib=NULL;
    p->utime=0;
    p->stime=0;
    p->starttime=0;
    p->cutime=0;
    p->cstime=0;
    p->prox=NULL;
    return p;
}

Sistema *cria_sistema(){//aloca struct de maneira segura
    Sistema *s=(Sistema *)malloc(sizeof(Sistema));
    s->mem_tot=NULL;
    s->ticks = 1000;
    return s;
}




