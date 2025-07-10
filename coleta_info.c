#include "info_processo.h"
#include <stdio.h>
#include <string.h>
#include <dirent.h>
#include <ctype.h>
#include <stdlib.h>





short int eh_num(const char *str)//ve se diretorio é PID simplesmente vendo se o nome do dir é um num
{   short int len=strlen(str);

    for(int i=0;i<len;i++)
    {
	if(str[i]<48 || str[i]>57) return 0;
    }
    return 1;
}

short int acha_atributo(char *linha, char *atributo){//confere se atributo que eu quero esta na linha
    if(strstr(linha,atributo)!=NULL)
	return 1;
    return 0;
}

char* extrai_string(char *linha){
	 char *aux=strchr(linha, ':');//char *strchr(char *string, int c)
	 if(aux){
		aux++;// pula o : e espaços
		while(isspace(*aux))
		    aux++;
		return aux;
	 }
	  return NULL;
}

Processo *armazena_info(){
    Processo *p=NULL;//simaão dizia pra sempre iniciar ponteiro no NULL, ent ta ai
    Processo *n=NULL;
    DIR *dir=NULL;//a grosso modo representa o diretorio
    struct dirent *entrada=NULL; //ino_t d_ino filenumber----char d_name[] filename
    dir= opendir("/proc");//DIR *opendir(const char *)
    if(dir==NULL)
	return p;
    while((entrada=readdir(dir))!=NULL){ //struct dirent *readdir(DIR *dir), percorre as entradas do diretorio(n sei como)
	if(eh_num(entrada->d_name)){
	    char caminho[269];
	    char aux[256];
	    char nome[256]="N/A"; char kThread[256]="N/A"; char Thread[256]="N/A"; char status[256]="N/A";
	    char vmsize[256]="N/A"; char vmrss[256]="N/A";char vmswap[256]="N/A";char user[256]="N/A";
	    char vmdata[256]="N/A";char vmstk[256]="N/A";char vmlib[256]="N/A";char vmexe[256]="N/A";
	    char vmpte[256]="N/A";unsigned long utime=0;unsigned long stime=0;unsigned long long starttime=0;unsigned long cutime=0;unsigned long cstime=0;
	    //essa de baixo  é dificil de explicar,só bota o caminho do arquivo no buffer
	    snprintf(caminho,sizeof(caminho),"/proc/%s/status",entrada->d_name);
	    FILE *fp=fopen(caminho,"r");//FILE *fopen(const char *filename, const char *mode)
	    if(fp!=NULL){
		while(fgets(aux,sizeof(aux),fp)){//fgets percorre linha por linha
		   // contador++;
		     aux[strcspn(aux,"\n")]=0;//gpt diz ser uma pratica correta, tira o \n da string
		    if(acha_atributo(aux,"Name")){	//primeira linha tem o nome
			char *s=extrai_string(aux);//extrai o nome da linha
			if(s)
			    strcpy(nome,s);
		    }
		    else if(acha_atributo(aux,"State:")){//linha 3  tem o status
			 char *s=extrai_string(aux);
			 if(s)
			     strcpy(status,s);//copia o s para o status
		    }
		    else if(acha_atributo(aux,"Uid")){//para pegar o uid tem q ler dois arquivos o status e o passw
			char *s=extrai_string(aux);
			    if(s){
				char uid[18];
				int i=0;
				while(!isspace(*(s+i))){
				    uid[i]=*(s+i);
				    i++;
				}
				uid[i]='\0';
				FILE *fa=fopen("/etc/passwd","r");//le o passwd
				if(fa){
					char line[256];
					while(fgets(line,sizeof(line),fa)){
					    char *user_pass=strtok(line,":");
					   // printf("Test: %s  ",user_pass);
					     strtok(NULL,":");
					     char *uid_pass=strtok(NULL,":");
					    // printf("Test: %s  ",uid_pass);
					     if(atoi(uid_pass) == atoi(uid)){//se o uid no passwd = ao do arquivo status
						strcpy(user,user_pass);//achou o nome do processo
						 fclose(fa);
						 break;
					     }
					}
				}
			    }
		    }


		    else if(acha_atributo(aux,"Kthread:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(kThread,s);
		    }
		    else if(acha_atributo(aux,"Threads:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(Thread,s);
		    }
		    else if(acha_atributo(aux,"VmData:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmdata,s);
		    }
		    else if(acha_atributo(aux,"VmStk:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmstk,s);
		    }
		    else if(acha_atributo(aux,"VmExe:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmexe,s);
		    }
		    else if(acha_atributo(aux,"VmLib:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmlib,s);
		    }
		    else if(acha_atributo(aux,"VmPTE:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmpte,s);
		    }
		    else if(acha_atributo(aux,"VmSize:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmsize,s);
		    }
		    else if(acha_atributo(aux,"VmRSS:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmrss,s);
		    }
		    else if(acha_atributo(aux,"VmSwap:")){
			char *s=extrai_string(aux);
			if(s)
			    strcpy(vmswap,s);
			break;
		    }
		}
		fclose(fp);

	    }
	    
	    snprintf(caminho,sizeof(caminho),"/proc/%s/stat",entrada->d_name);
	    fp=fopen(caminho,"r");
	     if(fp){//le o arquivo stat,(uma linha com varios campos)
	    	unsigned long lixo;
	    	char liXo[256];
	    	char lixinho;
		 fscanf(fp, "%lu (%[^)]) %c %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %ld %ld %ld %ld %llu",&lixo, liXo, &lixinho,&lixo, &lixo, &lixo, &lixo, &lixo,&lixo,&lixo, &lixo, &lixo, &lixo,&utime, &stime, &cutime, &cstime,&lixo, &lixo, &lixo, &lixo,&starttime);
		 fclose(fp);
	    }
	    p=cria_info_processo();//armazena coisa nas structs
	    if(p!=NULL){
		p->kthread=strdup(kThread);p->thread=strdup(Thread);p->PID=strdup(entrada->d_name);p->nome=strdup(nome);
		p->vmrss=strdup(vmrss);p->vmswap=strdup(vmswap);p->vmsize=strdup(vmsize);
		p->status=strdup(status);p->user=strdup(user);p->vmdata=strdup(vmdata);p->vmexe=strdup(vmexe);
		p->vmlib=strdup(vmlib);p->vmpte=strdup(vmpte);p->vmstk=strdup(vmstk);
	    p->utime=utime;p->stime=stime;p->starttime=starttime;p->cutime=cutime;p->cstime=cstime;
	    p->prox=n;
	    n=p;
	    }
	}
    }
    closedir(dir);
    return p;
}
Sistema *armazena_globais(){
    	    Sistema *s=NULL;

		float uptime = 0;
	    FILE *fp=fopen("/proc/stat","r");//FILE *fopen(const char *filename, const char *mode)
	    char linha[256];
	    char mem[256];
	    if(fp){
		int cpu=0;
		int user,nice,system,idle,iowait,irq,softirq,steal;
		int flag=0;
		while(fgets(linha,sizeof(linha),fp)){
		    if(flag==0){//para a primeira iteração, pegas os dados globais de cpu
			 sscanf(linha+3,"%d %d %d %d %d %d %d %d",&user,&nice,&system,&idle,&iowait,&irq,&softirq,&steal);
			 s=cria_sistema();
			 s->cpu_global[0]=user;s->cpu_global[1]=nice;s->cpu_global[2]=system;
			 s->cpu_global[3]=idle;s->cpu_global[4]=iowait;s->cpu_global[5]=irq;
			 s->cpu_global[6]=softirq;s->cpu_global[7]=steal;
			 flag=1;
		    }
		    else if(strstr("cpu",linha)){//para a segunda, dados individuais
			sscanf(linha+4,"%d %d %d %d %d %d %d %d",&user,&nice,&system,&idle,&iowait,&irq,&softirq,&steal);
			 s->cpu_s[cpu][0]=user;s->cpu_s[cpu][1]=nice;s->cpu_s[cpu][2]=system;
			 s->cpu_s[cpu][3]=idle;s->cpu_s[cpu][4]=iowait;s->cpu_s[cpu][5]=irq;
			 s->cpu_s[cpu][6]=softirq;s->cpu_s[cpu][7]=steal;
			 cpu++;
		    }
		}
	    }
	    fclose(fp);
	    fp=fopen("/proc/meminfo","r");//informações de memória do sistema
	    if(fp){
		fgets(linha,sizeof(linha),fp);
		    char *l=extrai_string(linha);
		    if(l)
			strcpy(mem,l);

	    }
	    fclose(fp);
	    s->mem_tot=strdup(mem);

		
		fp=fopen("/proc/uptime","r");//uptime
    	 if(fp){
    	 	fscanf(fp,"%f",&uptime);
    	 	fclose(fp);}
			
    	 s->uptime=uptime;

	
    
    return s;
}


// Funções para liberar memória (já existem no seu código)
void libera_processos(Processo *p) {
    while (p) {
        Processo *prox = p->prox;
        free(p->PID); free(p->nome); free(p->status); free(p->kthread);
        free(p->thread); free(p->vmsize); free(p->vmrss); free(p->vmswap);
        free(p->user); free(p->vmdata); free(p->vmstk); free(p->vmexe);
        free(p->vmpte); free(p->vmlib);
        free(p);
        p = prox;
    }
}

void libera_sistema(Sistema *s) {
    free(s->mem_tot);
    free(s);
}
		

    


    


