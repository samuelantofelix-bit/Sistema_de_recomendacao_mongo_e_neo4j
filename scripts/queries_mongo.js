

// ======================================================
// CONSULTAS AVANÇADAS — MONGODB
// ======================================================
//
// Caro Docente,
// Estas consultas devem ser executadas no Mongo Shell:
//
// docker exec -it mongodb mongosh
//
// Depois:
//
// use ecommerce
//
// As consultas abaixo demonstram operações avançadas
// em MongoDB utilizando:
//
// • Aggregation Pipeline
// • Document Joins ($lookup)
// • Desnormalização
// • Atualizações Parciais
// • Analytics em Document Databases
//
// ======================================================



// ======================================================
// Q1 — TOP 10 CATEGORIAS POR RECEITA TOTAL
// ======================================================
//
// OBJECTIVO:
// Identificar as categorias com maior receita,
// número de encomendas e rating médio.
//
// Esta consulta demonstra o poder do
// Aggregation Pipeline do MongoDB.
//
// OPERADORES UTILIZADOS:
// • $lookup
// • $group
// • $sort
// • $project
// • $unwind
//
// DEMONSTRA:
// • Analytics em documentos
// • Joins documentais
// • Processamento analítico
// • Aggregation Pipeline
//
// ======================================================

db.orders.aggregate([

  // --------------------------------------------------
  // Expandir array de produtos por encomenda
  // --------------------------------------------------

  {
    $unwind: "$items"
  },

  // --------------------------------------------------
  // Join com coleção products
  // --------------------------------------------------

  {
    $lookup: {

      from: "products",

      localField: "items.product_id",

      foreignField: "mongo_id",

      as: "product"
    }
  },

  // --------------------------------------------------
  // Expandir resultado do lookup
  // --------------------------------------------------

  {
    $unwind: "$product"
  },

  // --------------------------------------------------
  // Join com coleção reviews
  // --------------------------------------------------

  {
    $lookup: {

      from: "reviews",

      localField: "items.product_id",

      foreignField: "product_id",

      as: "reviews"
    }
  },

  // --------------------------------------------------
  // Agrupamento por categoria
  // --------------------------------------------------

  {
    $group: {

      _id: "$product.category",

      total_revenue: {

        $sum: {

          $multiply: [

            "$items.quantity",
            "$items.price"
          ]
        }
      },

      total_orders: {

        $sum: 1
      },

      avg_rating: {

        $avg: {

          $avg: "$reviews.rating"
        }
      }
    }
  },

  // --------------------------------------------------
  // Ordenar por receita
  // --------------------------------------------------

  {
    $sort: {

      total_revenue: -1
    }
  },

  // --------------------------------------------------
  // Top 10 categorias
  // --------------------------------------------------

  {
    $limit: 10
  },

  // --------------------------------------------------
  // Formatação do resultado
  // --------------------------------------------------

  {
    $project: {

      _id: 0,

      category: "$_id",

      total_revenue: 1,

      total_orders: 1,

      avg_rating: {

        $round: ["$avg_rating", 2]
      }
    }
  }

]).explain("executionStats")



// ======================================================
// Q2 — ATUALIZAÇÃO PARCIAL COMPLEXA
// ======================================================
//
// OBJECTIVO:
// Adicionar uma nova avaliação ao array
// recent_reviews[] mantendo apenas
// as 3 avaliações mais recentes.
//
// Esta abordagem implementa:
// • Desnormalização
// • Atualização parcial
// • Otimização de leitura
//
// O documento principal mantém apenas
// as reviews recentes para acesso rápido,
// enquanto a coleção reviews mantém
// o histórico completo.
//
// ======================================================



// ======================================================
// PASSO 1 — ADICIONAR NOVA REVIEW
// ======================================================

db.products.updateOne(

  {
    mongo_id: "product_1"
  },

  {
    $push: {

      recent_reviews: {

        $each: [

          {
            rating: 5,

            comment: "Excellent product!",

            created_at: new Date()
          }
        ],

        // ----------------------------------------------
        // Ordenar pelas mais recentes
        // ----------------------------------------------

        $sort: {

          created_at: -1
        },

        // ----------------------------------------------
        // Manter apenas 3 reviews
        // ----------------------------------------------

        $slice: 3
      }
    }
  }
)



// ======================================================
// PASSO 2 — RECALCULAR MÉDIA DE RATING
// ======================================================
//
// Esta consulta calcula o rating médio
// utilizando todas as avaliações da
// coleção reviews.
//
// ======================================================

db.products.aggregate([

  {
    $match: {

      mongo_id: "product_1"
    }
  },

  {
    $lookup: {

      from: "reviews",

      localField: "mongo_id",

      foreignField: "product_id",

      as: "reviews"
    }
  },

  {
    $project: {

      avg_rating: {

        $avg: "$reviews.rating"
      }
    }
  }

])



// ======================================================
// O QUE ESTA CONSULTA DEMONSTRA
// ======================================================
//
// • Desnormalização
// • Arrays embutidos
// • Atualizações parciais
// • Otimização para leitura rápida
// • Estratégia híbrida de armazenamento
//
// ======================================================