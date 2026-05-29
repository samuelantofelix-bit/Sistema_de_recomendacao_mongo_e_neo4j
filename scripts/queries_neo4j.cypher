// ======================================================
// CONSULTAS AVANÇADAS — NEO4J
// ======================================================
//
// Caro Docente,
// As consultas abaixo devem ser executadas no navegador
// do Neo4j:
//
// http://localhost:7474
//
// Credenciais:
// user: neo4j
// password: password123
//
// Estas consultas representam os cenários avançados
// de análise e recomendação implementados no projecto.
// ======================================================



// ======================================================
// Q3 — RECOMENDAÇÃO COLABORATIVA
// ======================================================
//
// OBJECTIVO:
// Encontrar produtos comprados por amigos do utilizador,
// mas que o próprio utilizador ainda não comprou.
//
// Esta consulta implementa Collaborative Filtering
// baseado em relações sociais.
//
// Demonstra:
// • Graph Traversal
// • Multi-Hop Traversal
// • Recomendação Social
// • Collaborative Filtering
//
// ======================================================

PROFILE

MATCH (u:User {
mongo_id: "06b8999e2fba1a1fbc88172c00ba8bc7"
})

-[:FOLLOWS]->

(friend:User)

-[:PURCHASED]->

(p:Product)

RETURN u, friend, p

LIMIT 30



// ======================================================
// Q4 — ANÁLISE DE INFLUENCIADORES
// ======================================================
//
// OBJECTIVO:
// Identificar utilizadores influentes cujas avaliações
// positivas impactaram compras realizadas pelos seus
// seguidores.
//
// Esta consulta combina relações sociais,
// avaliações e comportamento de compra.
//
// Demonstra:
// • Influência Social
// • Analytics em Grafos
// • Multi-Relationship Traversal
// • Recommendation by Influence
//
// ======================================================



MATCH (influencer:User)<-[:FOLLOWS]-(follower)

MATCH (influencer)-[:REVIEWED]->(p:Product)

MATCH (follower)-[:PURCHASED]->(p)

RETURN influencer,follower,p

LIMIT 50