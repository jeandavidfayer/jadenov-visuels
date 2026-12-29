P='Départ';mal='Enfant malade (certificat)'
CLIPS={
'15-minutes':dict(duree=12.6,tfin=10,fin='Tu notes l’heure<br>exacte, ou l’heure<br>du contrat&nbsp;?',scenes=[
 dict(t=0,txt='15 minutes de plus<br>chaque soir,<br><b>ça compte&nbsp;?</b>',vise='jour:4:depart',z=2.3),
 dict(t=2.3,txt='Lundi&nbsp;: départ<br>à <b>18 h 15</b>',vise='jour:4:depart',z=2.4,a=[dict(t=3.1,s='jour:4:depart',v='18:15')]),
 dict(t=4.1,txt='Mardi&nbsp;: pareil',vise='jour:5:depart',z=2.42,a=[dict(t=4.55,s='jour:5:depart',v='18:15')]),
 dict(t=4.95,txt='Mercredi&nbsp;: pareil',vise='jour:6:depart',z=2.42,a=[dict(t=5.35,s='jour:6:depart',v='18:15')]),
 dict(t=5.75,txt='Jeudi&nbsp;: pareil',vise='jour:7:depart',z=2.42,a=[dict(t=6.1,s='jour:7:depart',v='18:15')]),
 dict(t=6.5,txt='Dans la semaine&nbsp;:<br><b>1 heure de plus</b>',vise='#hs',z=2.4,cadre='#hs'),
 dict(t=8.2,txt='À reporter en heures<br>complémentaires',vise='#res dl div:nth-child(3)',z=2.4,cadre='#res dl div:nth-child(3)')]),
'enfant-malade':dict(duree=12.4,tfin=9.8,fin='Tu retires le bon<br>montant, ou tu<br>fais à peu près&nbsp;?',scenes=[
 dict(t=0,txt='Enfant malade<br>2 jours&nbsp;:<br><b>combien en moins&nbsp;?</b>',vise='jour:4:statut',z=2.3),
 dict(t=2.3,txt='Lundi&nbsp;: malade,<br>avec certificat',vise='jour:4:statut',z=2.4,a=[dict(t=3.1,s='jour:4:statut',v=mal)]),
 dict(t=4.3,txt='Mardi&nbsp;: malade<br>aussi',vise='jour:5:statut',z=2.4,a=[dict(t=5,s='jour:5:statut',v=mal)]),
 dict(t=6.2,txt='La retenue<br><b>se calcule seule</b>',vise='#res dl:nth-of-type(2) div:nth-child(2)',z=2.3,cadre='#res dl:nth-of-type(2) div:nth-child(2)'),
 dict(t=8.1,txt='Et le total<br>est à jour',vise='#res dl div:nth-child(5)',z=2.3,cadre='#res dl div:nth-child(5)')]),
'taux-horaire':dict(duree=12,tfin=9.4,fin='Tu as revu<br>ton taux horaire<br>pour 2027&nbsp;?',scenes=[
 dict(t=0,txt='Passer de 4,20&nbsp;€<br>à 4,50&nbsp;€ de l’heure&nbsp;:<br><b>ça change quoi&nbsp;?</b>',vise='.duo label:nth-child(1) input',z=2.3,cy=300),
 dict(t=2.5,txt='Tu changes<br><b>une seule case</b>',vise='.duo label:nth-child(1) input',z=2.7,cy=300,a=[dict(t=3.4,s='.duo label:nth-child(1) input',v='4,50')]),
 dict(t=5,txt='Tout le mois<br>se recalcule',vise='#res dl div:nth-child(5)',z=2.3,cadre='#res dl div:nth-child(5)'),
 dict(t=7.2,txt='Même le brut<br>mensualisé',vise='#res dl:nth-of-type(2) div:nth-child(1)',z=2.3,cadre='#res dl:nth-of-type(2) div:nth-child(1)')]),
'pajemploi-chiffres':dict(duree=12.4,tfin=9.9,fin='Pajemploi&nbsp;:<br>5 minutes, ou<br>une heure&nbsp;?',scenes=[
 dict(t=0,txt='Pajemploi&nbsp;:<br><b>tu recopies quoi,</b><br>exactement&nbsp;?',vise='#res dl div:nth-child(2)',z=2.2,cy=280),
 dict(t=2.4,txt='1. Les heures<br>normales',vise='#res dl div:nth-child(1)',z=2.4,cadre='#res dl div:nth-child(1)'),
 dict(t=4.2,txt='2. Les jours<br>d’activité',vise='#res dl div:nth-child(2)',z=2.4,cadre='#res dl div:nth-child(2)'),
 dict(t=6,txt='3. Les heures<br>en plus',vise='#res dl div:nth-child(3)',z=2.4,cadre='#res dl div:nth-child(3)'),
 dict(t=7.9,txt='4. Le salaire net<br>et l’entretien',vise='#res dl div:nth-child(5)',z=2.4,cadre='#res dl div:nth-child(5)')]),
}

tab=lambda k:dict(s=f'.tabs button:nth-child({k})',clic=1)
NET=[tab(4),dict(s='jour:21:depart',v='18:00'),tab(3),dict(s='jour:13:statut',v='Présent'),dict(s='jour:13:repas',clic=1),tab(2)]
for k in CLIPS:
    if k!='pajemploi-chiffres': CLIPS[k]['prep']=NET

for k in CLIPS:
    for s in CLIPS[k]['scenes']: s['z']=max(2.44,s['z'])
