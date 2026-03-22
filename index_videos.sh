#!/bin/bash

videos=(
"https://www.youtube.com/watch?v=FXT7OGxWiCk|Hoe maak ik een grasmaaier schoon?|Leer snel en eenvoudig hoe je aan grasmaaier in je eentje schoonmaakt."
"https://www.youtube.com/watch?v=kKUepgi9x3w|Hoe steek ik een kast in elkaar?|Instructie video voor een ikea kast in elkaar te steken."
"https://www.youtube.com/watch?v=CTP07aNGne4|Hoe verwissel ik mijn auto wiel?|Tutorial om je auto wiel te verwisselen bij een platte band."
"https://www.youtube.com/watch?v=rJ9AETRbeYc|Hoe houd ik mijn vaatwasser goed schoon?|Maakt je vaatwasser niet goed schoon? Hier zijn 6 tips om je vaatwasser te onderhouden."
"https://www.youtube.com/watch?v=cgEMcN-Mbgs|Stropdas Strikken Tutorial|Hoe je een stropdas kan strikken in slechts een minuut."
"https://www.youtube.com/watch?v=NWfHCDWeeJ0|Zo hang je een lamp op aan het plafond|Lamp ophangen aan het plafond? Wij leggen het je uit."
"https://www.youtube.com/watch?v=F2Ma7hGxStg|Hoe start je een auto met startkabels|Met deze video leer je hoe je een auto start met startkabels."
"https://www.youtube.com/watch?v=hief5B_wZdQ|Hoe herstel je een lekkend toilet?|Stappen om een doorlopend toilet te herstellen."
"https://www.youtube.com/watch?v=Q5FRHxmmlMU|Hoe was je een auto?|Waarop je moet letten als je je auto schoonmaakt."
"https://www.youtube.com/watch?v=LsFzTGQon04|Houten deur installeren|Installatie van een houten deur."
"https://www.youtube.com/watch?v=gdyFJTl4sMw|Gaten vullen in de muur: zo doe je dat|Stappenplan om gaten in de muur te vullen."
"https://www.youtube.com/watch?v=hlhEQ7UBJT4|Koepeltent opzetten?|Hoe zet je een koepeltent op."
"https://www.youtube.com/watch?v=n2G-YJT5vog|Hoe je grasmaaier reinigen?|Leer hoe je je grasmaaier reinigt."
"https://www.youtube.com/watch?v=ihbl-UO7_j8|Basis recept couscous stomen|Couscous maken zonder klontjes."
"https://www.youtube.com/watch?v=-xqRzRviJsk|Noedels met Kip|Heerlijke noedels met kip."
"https://www.youtube.com/watch?v=serN2MOJ7wU|Kip met Rijst|Heerlijke kip met rijst recept."
"https://www.youtube.com/watch?v=5Ztr5017kvk|Marokkaanse Couscous|Traditionele couscous maaltijd."
"https://www.youtube.com/watch?v=zxoImXW63uU|Pasta met broccoli en kip in roomsaus|Snelle pasta met kip en broccoli."
"https://www.youtube.com/watch?v=jbPdDA3QvZg|Hoe begin je met naaien|Introductie tot naaien."
"https://www.youtube.com/watch?v=weTYldXdudg|Shirt naaien voor beginners|Maak een basic shirt."
"https://www.youtube.com/watch?v=HLV3hJRCBLI|Hoe vervang je een lichtschakelaar|Lichtschakelaar vervangen."
"https://www.youtube.com/watch?v=g5sc18BryA4|Schakelaar aansluiten|Hoe sluit je een schakelaar aan."
"https://www.youtube.com/watch?v=7v6JtnyixlI|IKEA Pax Kast montage instructie|Pax kast montage."
"https://www.youtube.com/watch?v=NtUInM6Dbys|Doe het zelf kast|Zelf een kast bouwen."
"https://www.youtube.com/watch?v=QQ6DK9dQA74|Zelf een band vervangen|Zelf een autoband vervangen."
"https://www.youtube.com/watch?v=dgPpA3nGd_k|Hoe wissel je een band|Band wisselen uitleg."
"https://www.youtube.com/watch?v=U3DvEg-HmTs|Een band wisselen? Zo doe je dat zelf!|Band vervangen tutorial."
"https://www.youtube.com/watch?v=zZCAcLI6iNg|Achterband vervangen fiets met versnellingen|Fietsband vervangen."
"https://www.youtube.com/watch?v=r5Oc1qdrB68|Snel en makkelijk een BUITENBAND fiets monteren!|Fietsband monteren."
"https://www.youtube.com/watch?v=Q51zRdMT5R4|Monteren Sprint kledingkast|Kast installeren."
)

#!/bin/bash

for video in "${videos[@]}"; do
  IFS="|" read -r url title description <<< "$video"

  retries=0
  max_retries=3
  delay=10

  while [ $retries -lt $max_retries ]; do
    response=$(curl -s -X POST http://localhost:8000/index-video \
      -H "Content-Type: application/json" \
      -d "{
        \"url\":\"$url\",
        \"title\":\"$title\",
        \"description\":\"$description\"
      }")

    echo "$response"

    if echo "$response" | grep -q '"status":"indexed"'; then
      break
    fi

    echo "Retry $((retries+1)) in $delay seconds..."
    sleep $delay

    delay=$((delay * 2))  # exponential backoff
    retries=$((retries + 1))
  done

  echo ""
  sleep 2
done