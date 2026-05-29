Tîtulo do Projecto:  Sistema de Recomendação em Tempo Real com MongoDB e Neo4j

Sobre o SISTEMA

Para este projecto foi inplementa uma camada de persistência poliglota para o motor de recomendações
de um e-commerce, utilizando mongodb para armazenar documentos ricos em: utilizadores, produtos, encomendas 
e avalhações, dados reais provenientes de datasets públicos e gratuitos da plataforma "Brazilian E-commerce (OLIST)
Link (https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) no formato csv, para fácil leitura do python para o Mongodb,
com milhões de avaliações reais; o Neo4j para modelar e atravessar a rede social e de comportamento de compra. A camada python cordena os dois SGBDs usando o Mongo_id como chave de ligação.

ARQUITETURA

................................................
.         CAMADA DE APLICAÇÃO                  .
.    python cordena os sgbds em um pipiline    .
................................................
                   .                  .
                  .                    .
                 .                      .
                .                        .    
  ........................         ...........................................
  .      Mongodb         .         .            Neo4j                        .
  .                      .         .   Relação e travessia de grafo          .
  .  documentos          .mongo_id .                                         .
  .  (users,products,    .         . (Users, products, follows, purchased)   .
  .  orders,reviews)     .         ...........................................
  ........................       
             .                                          .
              .                                        .    
               .                                      .
                .                                    .
        ...................................................
        .             Chave de ligação:                   .
        .          (user_id e product_id)                 .
        .   O mesmo objecto do Mongodb é usado como       .
        .          propriedade nos nós Neo4j              .
        ...................................................

        Levantamento do Ambiente

        (1)---- Levantar conteiner

        docker-compose up -d

        (2)----- Inicializar Replica Set

        ---------> entrar no mongodb
        docker exec it mongodb mongosh

     Depois inicializa com:
        rs.initiate({
  _id: "rs0",
  members: [
    { _id: 0, host: "mongodb:27017" },
    { _id: 1, host: "mongodb2:27017" }
  ]
}) 

Instalação das bibliotecas:

pip install -r requeriments.txt

Importar os dados:

Primeiro o mongodb (contem os dados)
depois Neo4j (para travessia e calculo de recomendações , segundo os dados do mongodb)

criação da pasta que vai guardar os scripts python para sediar as BDs:

scripts/
       seed_mongo.py
       seed_neo4j.py

Executar as querys mongo:

mongosh e depois -----> load("scripts/queries_mongo.js")

Executar as querys Neo4j:

no navegador que usa, digite http://localhost:7474

vai pedir uma autenticação, use :
neo4j / password123

na aba neo4j$, execute: source scripts/queries_neo4j.cypher
python seripts/
             quert_combined.py

             


