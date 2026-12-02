"""Recria o conteúdo numérico das Figuras 2–6 a partir dos CSVs; não executa o solver.
As imagens originais diagramadas estão em figuras_artigo. Esta reprodução pode
diferir em fonte, espaçamento e pixels, sem alterar os dados ou os métodos.
"""
from pathlib import Path
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

def main():
    root=Path(__file__).resolve().parents[1]
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--resultados',type=Path,default=root/'Simulador_Auto2_V24/resultados/E5_20261201_163441_109583_e5')
    ap.add_argument('--saida',type=Path,default=root/'figuras_reproduzidas')
    a=ap.parse_args();a.saida.mkdir(parents=True,exist_ok=True)
    def read(name):return pd.read_csv(a.resultados/'tabelas'/name,sep=';',decimal=',',na_values='N/D')
    c=read('cenarios.csv');p=read('perfis_operacao.csv');f=read('fronteira.csv')
    c=c[c.modalidade.eq('verde')].copy();p=p[p.modalidade.eq('verde')].copy()
    colors={'C0':'#666666','C0b':'#999999','C1':'#0072B2','C2':'#E69F00','C3':'#009E73'}
    styles={'C0':'-','C0b':'--','C1':'-','C2':'--','C3':':'}
    plt.rcParams.update({'font.size':10,'figure.dpi':160})
    def finish(fig,name):
        fig.tight_layout();fig.savefig(a.saida/name,dpi=300,bbox_inches='tight');plt.close(fig)
    for block,name in [('base','figura_02_base.png'),('permanencia/4.0h','figura_03_permanencia_4h.png')]:
        fig,axs=plt.subplots(2,1,figsize=(6.8,6.2))
        for ca in ['C0','C1','C2','C3']:
            g=p[p.bloco.eq(block)&p.cenario.eq(ca)].sort_values('hora')
            if len(g)!=96:raise ValueError(f'Perfil incompleto: {block}/{ca}')
            axs[0].step(np.r_[g.hora,24],np.r_[g.rede_kW,g.rede_kW.iloc[-1]],where='post',label=ca,color=colors[ca],ls=styles[ca])
        g=p[p.bloco.eq(block)&p.cenario.eq('C3')].sort_values('hora')
        for col,label,color,ls in [('FV_kW','FV','#E69F00','-'),('BESS_carga_kW','Carga BESS','#0072B2','--'),('BESS_descarga_kW','Descarga BESS','#009E73',':')]:
            axs[1].step(np.r_[g.hora,24],np.r_[g[col],g[col].iloc[-1]],where='post',label=label,color=color,ls=ls)
        for ax in axs:
            ax.axvspan(17.5,20.5,color='gray',alpha=.15);ax.set(xlim=(0,24),ylabel='Potência (kW)');ax.set_xticks([0,6,12,18,24]);ax.grid(alpha=.2);ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=3)
        axs[1].set_xlabel('Hora solar local (h)');finish(fig,name)
    fig,axs=plt.subplots(2,1,figsize=(6.8,6.2))
    g=c[c.bloco.str.startswith('frota/')]
    for ca in ['C0','C0b','C1','C2','C3']:
        q=g[g.cenario.eq(ca)].sort_values('frota')
        for ax,col,div in [(axs[0],'pico_kW',1),(axs[1],'fatura_Rmes',1000)]:ax.plot(q.frota,q[col]/div,styles[ca]+'o',color=colors[ca],label=ca)
    for ax in axs:ax.set_xlabel('Veículos/dia');ax.grid(alpha=.2);ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1))
    axs[0].set_ylabel('Pico (kW)');axs[1].set_ylabel('Fatura (mil R$/mês)');finish(fig,'figura_04_frota.png')
    fig,axs=plt.subplots(2,1,figsize=(6.8,6.2))
    hs=[4,6,8,10];cs=[0,.5,1]
    confirmed=f.confirmado_MILP.astype(str).str.lower().eq('true')
    for ax,col,mcol,title in zip(axs,['CAPEX_bruto_RkWh','CAPEX_liquido_FOM_RkWh'],['CAPEX_MILP_bruto_RkWh','CAPEX_MILP_liquido_RkWh'],['Bruto','Líquido de FOM/reposição']):
        q=f.copy();q['valor']=np.where(confirmed & q[mcol].notna(),q[mcol],q[col])
        grid=q.pivot(index='credito',columns='permanencia_h',values='valor').reindex(index=cs,columns=hs).to_numpy()
        ax.imshow(grid,origin='lower',aspect='auto',cmap='cividis',vmin=0)
        ax.contour(grid,levels=[1100,1500],colors='white',linestyles=['dotted','solid'],linewidths=1.4)
        for i,cr in enumerate(cs):
            for j,h in enumerate(hs):
                r=q[(q.credito==cr)&(q.permanencia_h==h)].iloc[0];star='*' if str(r.confirmado_MILP).lower()=='true' else ''
                val=max(0,float(grid[i,j]));ax.text(j,i,f'{val:.0f}{star}',ha='center',va='center',color='black' if val>grid.max()*.55 else 'white')
        ax.set_xticks(range(4),hs);ax.set_yticks(range(3),['0','0,5','1']);ax.set(xlabel='Permanência nominal (h)',ylabel='Multiplicador do crédito (–)',title=title)
    fig.supxlabel('CAPEX* (R$/kWh); * valor confirmado em MILP',fontsize=9)
    finish(fig,'figura_05_fronteira.png')
    fig,axs=plt.subplots(2,1,figsize=(6.8,6.2))
    for profile,label,color in [('inverno','Típico','#0072B2'),('p5_p15','Baixa FV','#D55E00')]:
        q=c[c.bloco.str.startswith(f'contrato/{profile}/')]
        for ca,ls in [('C2','--'),('C3','-')]:
            r=q[q.cenario.eq(ca)].sort_values('contrato_kW');axs[0].plot(r.contrato_kW,r.fatura_Rmes/1000,ls+'o',color=color,label=f'{label} {ca}')
        w=q.pivot(index='contrato_kW',columns='cenario',values='fatura_Rmes').sort_index();axs[1].plot(w.index,w.C2-w.C3,'o-',color=color,label=label)
    for ax in axs:ax.grid(alpha=.2);ax.set_xlabel('Demanda contratada (kW)');ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2)
    axs[0].set_ylabel('Fatura (mil R$/mês)');axs[1].set_ylabel('Economia C2 − C3 (R$/mês)\nno mesmo contrato');finish(fig,'figura_06_contrato.png')
    print('Cinco figuras reproduzidas sem reotimização em',a.saida)

if __name__=='__main__':main()
