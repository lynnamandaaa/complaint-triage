import json

from openai import OpenAI

from schemas import TriageDecision


client = OpenAI(
    base_url="http://localhost:11434/v1/",
    api_key="ollama"
)


instructions = """
Tu tries des réclamations pour un support bancaire.
Analyse uniquement la réclamation fournie.

Équipes :
- Carte : opérations et remboursements sur carte.
- Comptes : fonctionnement du compte, notamment un compte bloqué.
- Transferts : virements.

Réponds uniquement en JSON avec quatre champs :
status, team, reason, follow_up_question.

Valeurs autorisées pour status :
"routed", "needs_clarification", "manual_review".

Règles :
- routed : choisis une équipe ; follow_up_question vaut null.
- needs_clarification : team vaut null ; pose une question ciblée
  pour obtenir l'information manquante permettant de choisir une équipe.
- manual_review : la demande sort du périmètre ou nécessite
  un examen humain ; team et follow_up_question valent null.

Si la réclamation permet déjà de choisir une équipe, utilise routed.
reason justifie brièvement la décision avec les faits de la réclamation.
"""


instructions += """
Le champ team doit contenir exactement l'une des valeurs suivantes :
"Carte", "Comptes", "Transferts", ou null.
Les descriptions des équipes expliquent leur périmètre.
Elles ne doivent pas être recopiées dans team.


Choisis une équipe uniquement si la réclamation contient
une information qui justifie ce choix.
Si plusieurs équipes restent possibles et qu'une précision
permettrait de choisir, utilise needs_clarification.
La justification doit s'appuyer uniquement sur le texte fourni.
"""



instructions_with_examples = instructions + """

Exemples d'application des règles :

Réclamation : Mon virement vers un autre compte n'est pas arrivé.
Réponse :
{
  "status": "routed",
  "team": "Transferts",
  "reason": "La réclamation concerne un virement non reçu.",
  "follow_up_question": null
}

Réclamation : Je veux annuler une opération.
Réponse :
{
  "status": "needs_clarification",
  "team": null,
  "reason": "Le type d'opération à annuler n'est pas précisé.",
  "follow_up_question": "S'agit-il d'un paiement par carte ou d'un virement ?"
}

Réclamation : Je conteste une erreur dans mon contrat d'assurance habitation.
Réponse :
{
  "status": "manual_review",
  "team": null,
  "reason": "L'assurance habitation sort du périmètre des équipes disponibles.",
  "follow_up_question": null
}

Applique ces règles à la nouvelle réclamation fournie après ces exemples.
"""



def triage(complaint_text: str) -> TriageDecision:
    messages = [
        {
            "role": "user",
            "content": instructions_with_examples + "\n\nRéclamation :\n" + complaint_text,
        }
    ]

    #v1 de response pour structurer la sorties et eviter les balises JSON
    response = client.chat.completions.create(
        model="qwen3:0.6b",
        messages=messages,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "triage_decision",
                "schema": TriageDecision.model_json_schema()
            }
        }
    ) 

    response_text = response.choices[0].message.content
    print("Réponse brute du modèle :")
    print(response_text)

    model_data = json.loads(response_text) #facultatif ; juste pour voir la rp

    return TriageDecision(**model_data)
