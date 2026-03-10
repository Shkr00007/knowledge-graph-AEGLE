# # # # from fastapi import APIRouter, Query
# # # # from arangodb.arango_client import get_db

# # # # router = APIRouter()
# # # # db = get_db()


# # # # # -------------------------------------------------
# # # # # Helper: resolve biomedical node by name
# # # # # -------------------------------------------------
# # # # def get_bio_node_by_name(name: str, entity_type: str):
# # # #     aql = """
# # # #     FOR n IN nodes
# # # #       FILTER n.source_file == "medical_csv"
# # # #       FILTER n.entity_type == @etype
# # # #       FILTER LOWER(n.raw.name) == LOWER(@name)
# # # #       RETURN n
# # # #     """
# # # #     res = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={"name": name, "etype": entity_type}
# # # #         )
# # # #     )
# # # #     return res[0] if res else None


# # # # # -------------------------------------------------
# # # # # DRUG → Diseases + Genes
# # # # # -------------------------------------------------
# # # # @router.get("/biomedical/drug/{drug_name}")
# # # # def drug_to_disease_gene(drug_name: str):
# # # #     drug = get_bio_node_by_name(drug_name, "drug")
# # # #     if not drug:
# # # #         return {"error": "Drug not found in biomedical KG"}

# # # #     aql = """
# # # #     FOR v,e IN 1..1 ANY @start edges
# # # #       FILTER v.source_file == "medical_csv"
# # # #       RETURN {
# # # #         type: v.entity_type,
# # # #         name: v.raw.name,
# # # #         relation: e.relation
# # # #       }
# # # #     """

# # # #     related = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={"start": drug["_id"]}
# # # #         )
# # # #     )

# # # #     return {
# # # #         "drug": drug["raw"]["name"],
# # # #         "related": related
# # # #     }


# # # # # -------------------------------------------------
# # # # # DISEASE → Drugs + Genes
# # # # # -------------------------------------------------
# # # # @router.get("/biomedical/disease/{disease_name}")
# # # # def disease_to_drug_gene(disease_name: str):
# # # #     disease = get_bio_node_by_name(disease_name, "disease")
# # # #     if not disease:
# # # #         return {"error": "Disease not found in biomedical KG"}

# # # #     aql = """
# # # #     FOR v,e IN 1..1 ANY @start edges
# # # #       FILTER v.source_file == "medical_csv"
# # # #       RETURN {
# # # #         type: v.entity_type,
# # # #         name: v.raw.name,
# # # #         relation: e.relation
# # # #       }
# # # #     """

# # # #     related = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={"start": disease["_id"]}
# # # #         )
# # # #     )

# # # #     return {
# # # #         "disease": disease["raw"]["name"],
# # # #         "related": related
# # # #     }


# # # # # -------------------------------------------------
# # # # # DISEASE ↔ DRUG CHECK
# # # # # -------------------------------------------------
# # # # @router.get("/biomedical/check")
# # # # def check_disease_drug(
# # # #     disease: str = Query(...),
# # # #     drug: str = Query(...)
# # # # ):
# # # #     disease_node = get_bio_node_by_name(disease, "disease")
# # # #     drug_node = get_bio_node_by_name(drug, "drug")

# # # #     if not disease_node or not drug_node:
# # # #         return {"match": False, "reason": "Disease or drug not found"}

# # # #     aql = """
# # # #     FOR v,e IN 1..2 ANY @start edges
# # # #       FILTER v._id == @target
# # # #       RETURN e.relation
# # # #     """

# # # #     rels = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={
# # # #                 "start": disease_node["_id"],
# # # #                 "target": drug_node["_id"]
# # # #             }
# # # #         )
# # # #     )

# # # #     return {
# # # #         "disease": disease,
# # # #         "drug": drug,
# # # #         "related": len(rels) > 0,
# # # #         "relations": rels
# # # #     }
# # # # from fastapi import APIRouter, Query
# # # # from arangodb.arango_client import get_db

# # # # router = APIRouter(prefix="/biomedical", tags=["Biomedical KG"])
# # # # db = get_db()


# # # # # =========================================================
# # # # # Helper: Resolve biomedical node safely by name
# # # # # =========================================================
# # # # def get_bio_node_by_name(name: str, entity_type: str):
# # # #     """
# # # #     Resolve ONE biomedical node (drug / disease / gene / protein)
# # # #     Safe: LIMIT 1, tolerant name matching
# # # #     """
# # # #     aql = """
# # # #     FOR n IN nodes
# # # #       FILTER n.source_file == "medical_csv"
# # # #       FILTER n.entity_type == @etype
# # # #       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
# # # #       LIMIT 1
# # # #       RETURN n
# # # #     """
# # # #     res = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={
# # # #                 "name": name,
# # # #                 "etype": entity_type
# # # #             }
# # # #         )
# # # #     )
# # # #     return res[0] if res else None


# # # # # =========================================================
# # # # # DRUG → Diseases / Genes / Proteins
# # # # # =========================================================
# # # # @router.get("/drug/{drug_name}")
# # # # def drug_to_entities(drug_name: str):
# # # #     drug = get_bio_node_by_name(drug_name, "drug")
# # # #     if not drug:
# # # #         return {"error": "Drug not found in biomedical KG"}

# # # #     aql = """
# # # #     FOR v,e IN 1..1 ANY @start edges
# # # #       FILTER v.source_file == "medical_csv"
# # # #       LIMIT 200
# # # #       RETURN {
# # # #         type: v.entity_type,
# # # #         name: v.raw.name,
# # # #         relation: e.relation
# # # #       }
# # # #     """

# # # #     related = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={"start": drug["_id"]}
# # # #         )
# # # #     )

# # # #     return {
# # # #         "input": {
# # # #             "type": "drug",
# # # #             "name": drug["raw"]["name"]
# # # #         },
# # # #         "count": len(related),
# # # #         "related": related
# # # #     }


# # # # # =========================================================
# # # # # DISEASE → Drugs / Genes / Proteins
# # # # # =========================================================
# # # # @router.get("/disease/{disease_name}")
# # # # def disease_to_entities(disease_name: str):
# # # #     disease = get_bio_node_by_name(disease_name, "disease")
# # # #     if not disease:
# # # #         return {"error": "Disease not found in biomedical KG"}

# # # #     aql = """
# # # #     FOR v,e IN 1..1 ANY @start edges
# # # #       FILTER v.source_file == "medical_csv"
# # # #       LIMIT 200
# # # #       RETURN {
# # # #         type: v.entity_type,
# # # #         name: v.raw.name,
# # # #         relation: e.relation
# # # #       }
# # # #     """

# # # #     related = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={"start": disease["_id"]}
# # # #         )
# # # #     )

# # # #     return {
# # # #         "input": {
# # # #             "type": "disease",
# # # #             "name": disease["raw"]["name"]
# # # #         },
# # # #         "count": len(related),
# # # #         "related": related
# # # #     }


# # # # # =========================================================
# # # # # GENE / PROTEIN → Diseases / Drugs
# # # # # =========================================================
# # # # @router.get("/bio/{entity_type}/{entity_name}")
# # # # def gene_or_protein_to_entities(entity_type: str, entity_name: str):
# # # #     """
# # # #     entity_type: gene | protein
# # # #     """
# # # #     if entity_type not in ["gene", "protein"]:
# # # #         return {"error": "entity_type must be gene or protein"}

# # # #     node = get_bio_node_by_name(entity_name, entity_type)
# # # #     if not node:
# # # #         return {"error": f"{entity_type} not found in biomedical KG"}

# # # #     aql = """
# # # #     FOR v,e IN 1..1 ANY @start edges
# # # #       FILTER v.source_file == "medical_csv"
# # # #       LIMIT 200
# # # #       RETURN {
# # # #         type: v.entity_type,
# # # #         name: v.raw.name,
# # # #         relation: e.relation
# # # #       }
# # # #     """

# # # #     related = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={"start": node["_id"]}
# # # #         )
# # # #     )

# # # #     return {
# # # #         "input": {
# # # #             "type": entity_type,
# # # #             "name": node["raw"]["name"]
# # # #         },
# # # #         "count": len(related),
# # # #         "related": related
# # # #     }


# # # # # =========================================================
# # # # # DISEASE ↔ DRUG CHECK
# # # # # =========================================================
# # # # @router.get("/check")
# # # # def check_disease_drug(
# # # #     disease: str = Query(...),
# # # #     drug: str = Query(...)
# # # # ):
# # # #     disease_node = get_bio_node_by_name(disease, "disease")
# # # #     drug_node = get_bio_node_by_name(drug, "drug")

# # # #     if not disease_node or not drug_node:
# # # #         return {
# # # #             "related": False,
# # # #             "reason": "Disease or drug not found"
# # # #         }

# # # #     aql = """
# # # #     FOR v,e IN 1..2 ANY @start edges
# # # #       FILTER v._id == @target
# # # #       LIMIT 1
# # # #       RETURN e.relation
# # # #     """

# # # #     rels = list(
# # # #         db.aql.execute(
# # # #             aql,
# # # #             bind_vars={
# # # #                 "start": disease_node["_id"],
# # # #                 "target": drug_node["_id"]
# # # #             }
# # # #         )
# # # #     )

# # # #     return {
# # # #         "disease": disease,
# # # #         "drug": drug,
# # # #         "related": len(rels) > 0,
# # # #         "relations": rels
# # # #     }

# # # from llm.ollama_client import ollama
# # # from fastapi import APIRouter, Query
# # # from arangodb.arango_client import get_db

# # # router = APIRouter(prefix="/biomedical", tags=["Biomedical KG"])
# # # db = get_db()

# # # # =========================================================
# # # # Helper: resolve biomedical node by name + type (SAFE)
# # # # =========================================================
# # # def get_bio_node_by_name(name: str, entity_type: str):
# # #     """
# # #     Resolve ONE biomedical node by name + type
# # #     Uses LIKE + LIMIT 1 to avoid memory explosion
# # #     """
# # #     aql = """
# # #     FOR n IN nodes
# # #       FILTER n.source_file == "medical_csv"
# # #       FILTER n.entity_type == @etype
# # #       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
# # #       LIMIT 1
# # #       RETURN n
# # #     """
# # #     res = list(
# # #         db.aql.execute(
# # #             aql,
# # #             bind_vars={"name": name, "etype": entity_type}
# # #         )
# # #     )
# # #     return res[0] if res else None


# # # # =========================================================
# # # # Helper: resolve biomedical node WITHOUT knowing type
# # # # =========================================================
# # # def resolve_bio_node_any_type(name: str):
# # #     """
# # #     Resolve a biomedical node without knowing whether
# # #     it is drug / disease / gene / protein
# # #     """
# # #     aql = """
# # #     FOR n IN nodes
# # #       FILTER n.source_file == "medical_csv"
# # #       FILTER n.entity_type IN ["drug", "disease", "gene", "protein"]
# # #       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
# # #       LIMIT 1
# # #       RETURN n
# # #     """
# # #     res = list(db.aql.execute(aql, bind_vars={"name": name}))
# # #     return res[0] if res else None


# # # # =========================================================
# # # # DRUG → Diseases / Genes / Proteins
# # # # =========================================================
# # # @router.get("/drug/{drug_name}")
# # # def drug_to_entities(drug_name: str):
# # #     drug = get_bio_node_by_name(drug_name, "drug")
# # #     if not drug:
# # #         return {"error": "Drug not found in biomedical KG"}

# # #     aql = """
# # #     FOR v,e IN 1..1 ANY @start edges
# # #       FILTER v.source_file == "medical_csv"
# # #       LIMIT 200
# # #       RETURN {
# # #         type: v.entity_type,
# # #         name: v.raw.name,
# # #         relation: e.relation
# # #       }
# # #     """

# # #     related = list(
# # #         db.aql.execute(aql, bind_vars={"start": drug["_id"]})
# # #     )

# # #     return {
# # #         "input": {
# # #             "type": "drug",
# # #             "name": drug["raw"]["name"]
# # #         },
# # #         "count": len(related),
# # #         "related": related
# # #     }


# # # # =========================================================
# # # # DISEASE → Drugs / Genes / Proteins
# # # # =========================================================
# # # @router.get("/disease/{disease_name}")
# # # def disease_to_entities(disease_name: str):
# # #     disease = get_bio_node_by_name(disease_name, "disease")
# # #     if not disease:
# # #         return {"error": "Disease not found in biomedical KG"}

# # #     aql = """
# # #     FOR v,e IN 1..1 ANY @start edges
# # #       FILTER v.source_file == "medical_csv"
# # #       LIMIT 200
# # #       RETURN {
# # #         type: v.entity_type,
# # #         name: v.raw.name,
# # #         relation: e.relation
# # #       }
# # #     """

# # #     related = list(
# # #         db.aql.execute(aql, bind_vars={"start": disease["_id"]})
# # #     )

# # #     return {
# # #         "input": {
# # #             "type": "disease",
# # #             "name": disease["raw"]["name"]
# # #         },
# # #         "count": len(related),
# # #         "related": related
# # #     }


# # # # =========================================================
# # # # GENE / PROTEIN → Drugs / Diseases
# # # # =========================================================
# # # @router.get("/bio/{entity_type}/{entity_name}")
# # # def gene_or_protein_to_entities(entity_type: str, entity_name: str):
# # #     if entity_type not in ["gene", "protein"]:
# # #         return {"error": "entity_type must be gene or protein"}

# # #     node = get_bio_node_by_name(entity_name, entity_type)
# # #     if not node:
# # #         return {"error": f"{entity_type} not found in biomedical KG"}

# # #     aql = """
# # #     FOR v,e IN 1..1 ANY @start edges
# # #       FILTER v.source_file == "medical_csv"
# # #       LIMIT 200
# # #       RETURN {
# # #         type: v.entity_type,
# # #         name: v.raw.name,
# # #         relation: e.relation
# # #       }
# # #     """

# # #     related = list(
# # #         db.aql.execute(aql, bind_vars={"start": node["_id"]})
# # #     )

# # #     return {
# # #         "input": {
# # #             "type": entity_type,
# # #             "name": node["raw"]["name"]
# # #         },
# # #         "count": len(related),
# # #         "related": related
# # #     }


# # # # =========================================================
# # # # 🔥 UNIFIED LOOKUP (USER GIVES ANY NAME)
# # # # =========================================================
# # # @router.get("/lookup/{entity_name}")
# # # # def biomedical_lookup(entity_name: str):
# # # #     """
# # # #     User can give:
# # # #     - drug name
# # # #     - disease name
# # # #     - gene name
# # # #     - protein name
# # # #     """
# # # #     node = resolve_bio_node_any_type(entity_name)
# # # #     if not node:
# # # #         return {"error": "Entity not found in biomedical KG"}

# # # #     aql = """
# # # #     FOR v,e IN 1..1 ANY @start edges
# # # #       FILTER v.source_file == "medical_csv"
# # # #       LIMIT 200
# # # #       RETURN {
# # # #         type: v.entity_type,
# # # #         name: v.raw.name,
# # # #         relation: e.relation
# # # #       }
# # # #     """

# # # #     related = list(
# # # #         db.aql.execute(aql, bind_vars={"start": node["_id"]})
# # # #     )

# # # #     return {
# # # #         "input": {
# # # #             "type": node["entity_type"],
# # # #             "name": node["raw"]["name"]
# # # #         },
# # # #         "count": len(related),
# # # #         "related": related
# # # #     }
# # # @router.get("/lookup/{name}")
# # # def biomedical_lookup_with_llm(name: str):
# # #     """
# # #     Unified biomedical lookup + LLM reasoning
# # #     """

# # #     # Resolve entity (any type)
# # #     node = resolve_bio_node_any_type(name)
# # #     if not node:
# # #         return {"error": "Entity not found in biomedical KG"}

# # #     # Fetch KG relations (SAFE)
# # #     aql = """
# # #     FOR v,e IN 1..1 ANY @start edges
# # #       FILTER v.source_file == "medical_csv"
# # #       LIMIT 50
# # #       RETURN {
# # #         type: v.entity_type,
# # #         name: v.raw.name,
# # #         relation: e.relation
# # #       }
# # #     """

# # #     related = list(
# # #         db.aql.execute(aql, bind_vars={"start": node["_id"]})
# # #     )

# # #     # LLM prompt
# # #     prompt = f"""
# # # You are a biomedical expert.

# # # Entity:
# # # Type: {node['entity_type']}
# # # Name: {node['raw']['name']}

# # # Known biomedical relationships:
# # # {related}

# # # Explain:
# # # 1. What this entity is
# # # 2. Its biomedical relevance
# # # 3. How these relationships matter clinically
# # # Keep it concise.
# # # """

# # #     # 🔥 LLM CALL
# # #     llm_answer = ollama(prompt)

# # #     return {
# # #         "entity": {
# # #             "type": node["entity_type"],
# # #             "name": node["raw"]["name"]
# # #         },
# # #         "kg_facts": related,
# # #         "llm_summary": llm_answer
# # #     }


# # # # =========================================================
# # # # DISEASE ↔ DRUG CHECK
# # # # =========================================================
# # # @router.get("/check")
# # # def check_disease_drug(
# # #     disease: str = Query(...),
# # #     drug: str = Query(...)
# # # ):
# # #     disease_node = get_bio_node_by_name(disease, "disease")
# # #     drug_node = get_bio_node_by_name(drug, "drug")

# # #     if not disease_node or not drug_node:
# # #         return {
# # #             "related": False,
# # #             "reason": "Disease or drug not found"
# # #         }

# # #     aql = """
# # #     FOR v,e IN 1..2 ANY @start edges
# # #       FILTER v._id == @target
# # #       LIMIT 1
# # #       RETURN e.relation
# # #     """

# # #     rels = list(
# # #         db.aql.execute(
# # #             aql,
# # #             bind_vars={
# # #                 "start": disease_node["_id"],
# # #                 "target": drug_node["_id"]
# # #             }
# # #         )
# # #     )

# # #     return {
# # #         "disease": disease,
# # #         "drug": drug,
# # #         "related": len(rels) > 0,
# # #         "relations": rels
# # #     }
# # # @router.get("/lookup/{name}")
# # # def biomedical_lookup_with_llm(name: str):
# # #     """
# # #     Smart biomedical lookup:
# # #     - Detects entity type
# # #     - Fetches KG relations
# # #     - Runs LLM inference
# # #     """

# # #     # Try resolving entity type
# # #     for etype in ["drug", "disease", "gene", "protein"]:
# # #         node = get_bio_node_by_name(name, etype)
# # #         if node:
# # #             entity_type = etype
# # #             break
# # #     else:
# # #         return {"error": "Entity not found in biomedical KG"}

# # #     # Fetch KG relations (SAFE: 1-hop)
# # #     aql = """
# # #     FOR v,e IN 1..1 ANY @start edges
# # #       FILTER v.source_file == "medical_csv"
# # #       LIMIT 50
# # #       RETURN {
# # #         type: v.entity_type,
# # #         name: v.raw.name,
# # #         relation: e.relation
# # #       }
# # #     """

# # #     related = list(
# # #         db.aql.execute(
# # #             aql,
# # #             bind_vars={"start": node["_id"]}
# # #         )
# # #     )

# # #     # Build LLM prompt
# # #     prompt = f"""
# # # You are a biomedical expert.

# # # Entity:
# # # Type: {entity_type}
# # # Name: {node['raw']['name']}

# # # Known relationships:
# # # {related}

# # # Explain:
# # # 1. What this entity is
# # # 2. Its biomedical relevance
# # # 3. How these relationships matter clinically
# # # Keep it concise and factual.
# # # """

# # #     llm_answer = ollama(prompt)

# # #     return {
# # #         "entity": {
# # #             "type": entity_type,
# # #             "name": node["raw"]["name"]
# # #         },
# # #         "kg_facts": related,
# # #         "llm_summary": llm_answer
# # #     }
# # from fastapi import APIRouter, Query
# # from arangodb.arango_client import get_db
# # from llm.ollama_client import ollama
# # from observability.xai_context import XAIContext
# # import time

# # router = APIRouter(prefix="/biomedical", tags=["Biomedical KG"])
# # db = get_db()

# # # =========================================================
# # # Helpers
# # # =========================================================

# # def get_bio_node_by_name(name: str, entity_type: str):
# #     aql = """
# #     FOR n IN nodes
# #       FILTER n.source_file == "medical_csv"
# #       FILTER n.entity_type == @etype
# #       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
# #       LIMIT 1
# #       RETURN n
# #     """
# #     res = list(
# #         db.aql.execute(aql, bind_vars={"name": name, "etype": entity_type})
# #     )
# #     return res[0] if res else None


# # def resolve_bio_node_any_type(name: str):
# #     aql = """
# #     FOR n IN nodes
# #       FILTER n.source_file == "medical_csv"
# #       FILTER n.entity_type IN ["drug", "disease", "gene", "protein"]
# #       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
# #       LIMIT 1
# #       RETURN n
# #     """
# #     res = list(db.aql.execute(aql, bind_vars={"name": name}))
# #     return res[0] if res else None


# # # =========================================================
# # # DRUG → Biomedical entities
# # # =========================================================

# # @router.get("/drug/{drug_name}")
# # def drug_to_entities(drug_name: str):
# #     xai = XAIContext(endpoint="/biomedical/drug/{drug_name}")
# #     xai.trace["request"]["inputs"] = {"drug_name": drug_name}

# #     start = time.time()
# #     drug = get_bio_node_by_name(drug_name, "drug")
# #     duration = (time.time() - start) * 1000

# #     xai.add_tool("arangodb", "graph_db", "resolve_drug")
# #     xai.add_span("retrieval", round(duration, 2), outputs={"found": bool(drug)})

# #     if not drug:
# #         return {
# #             "data": {"error": "Drug not found in biomedical KG"},
# #             "trace": xai.finalize()
# #         }

# #     aql = """
# #     FOR v,e IN 1..1 ANY @start edges
# #       FILTER v.source_file == "medical_csv"
# #       LIMIT 200
# #       RETURN {
# #         type: v.entity_type,
# #         name: v.raw.name,
# #         relation: e.relation
# #       }
# #     """

# #     start = time.time()
# #     related = list(db.aql.execute(aql, bind_vars={"start": drug["_id"]}))
# #     duration = (time.time() - start) * 1000

# #     xai.add_span(
# #         "graph_reasoning",
# #         round(duration, 2),
# #         outputs={"relationships": len(related)}
# #     )

# #     return {
# #         "data": {
# #             "input": {"type": "drug", "name": drug["raw"]["name"]},
# #             "count": len(related),
# #             "related": related
# #         },
# #         "trace": xai.finalize()
# #     }


# # # =========================================================
# # # UNIFIED BIOMEDICAL LOOKUP + LLM
# # # =========================================================

# # @router.get("/lookup/{name}")
# # def biomedical_lookup_with_llm(name: str):
# #     xai = XAIContext(endpoint="/biomedical/lookup/{name}")
# #     xai.trace["request"]["inputs"] = {"name": name}

# #     start = time.time()
# #     node = resolve_bio_node_any_type(name)
# #     duration = (time.time() - start) * 1000

# #     xai.add_tool("arangodb", "graph_db", "resolve_biomedical_entity")
# #     xai.add_span("retrieval", round(duration, 2), outputs={"found": bool(node)})

# #     if not node:
# #         return {
# #             "data": {"error": "Entity not found in biomedical KG"},
# #             "trace": xai.finalize()
# #         }

# #     aql = """
# #     FOR v,e IN 1..1 ANY @start edges
# #       FILTER v.source_file == "medical_csv"
# #       LIMIT 50
# #       RETURN {
# #         type: v.entity_type,
# #         name: v.raw.name,
# #         relation: e.relation
# #       }
# #     """

# #     start = time.time()
# #     related = list(db.aql.execute(aql, bind_vars={"start": node["_id"]}))
# #     duration = (time.time() - start) * 1000

# #     xai.add_span(
# #         "graph_reasoning",
# #         round(duration, 2),
# #         outputs={"relationships": len(related)}
# #     )

# #     prompt = f"""
# # You are a biomedical expert.

# # Entity:
# # Type: {node['entity_type']}
# # Name: {node['raw']['name']}

# # Known biomedical relationships:
# # {related}

# # Explain:
# # 1. What this entity is
# # 2. Its biomedical relevance
# # 3. Clinical implications
# # Keep it concise and factual.
# # """

# #     start = time.time()
# #     llm_answer = ollama(prompt)
# #     duration = (time.time() - start) * 1000

# #     xai.trace["inference"]["model"] = "ollama"
# #     xai.trace["inference"]["raw_response"] = llm_answer
# #     xai.add_span("inference", round(duration, 2))

# #     return {
# #         "data": {
# #             "entity": {
# #                 "type": node["entity_type"],
# #                 "name": node["raw"]["name"]
# #             },
# #             "kg_facts": related,
# #             "llm_summary": llm_answer
# #         },
# #         "trace": xai.finalize()
# #     }


# from fastapi import APIRouter, Query, Request
# from arangodb.arango_client import get_db
# from llm.ollama_client import ollama
# from observability.xai_context import XAIContext
# import time

# router = APIRouter(prefix="/biomedical", tags=["Biomedical KG"])
# db = get_db()

# # =========================================================
# # Helpers
# # =========================================================

# def get_bio_node_by_name(name: str, entity_type: str):
#     aql = """
#     FOR n IN nodes
#       FILTER n.source_file == "medical_csv"
#       FILTER n.entity_type == @etype
#       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
#       LIMIT 1
#       RETURN n
#     """
#     res = list(
#         db.aql.execute(aql, bind_vars={"name": name, "etype": entity_type})
#     )
#     return res[0] if res else None


# def resolve_bio_node_any_type(name: str):
#     aql = """
#     FOR n IN nodes
#       FILTER n.source_file == "medical_csv"
#       FILTER n.entity_type IN ["drug", "disease", "gene", "protein"]
#       FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
#       LIMIT 1
#       RETURN n
#     """
#     res = list(db.aql.execute(aql, bind_vars={"name": name}))
#     return res[0] if res else None


# # =========================================================
# # DRUG → BIOMEDICAL RELATIONSHIPS
# # =========================================================

# @router.get("/drug/{drug_name}")
# def drug_to_entities(drug_name: str, request: Request):
#     xai: XAIContext = request.state.xai
#     xai.trace["request"]["inputs"] = {"drug_name": drug_name}

#     start = time.time()
#     drug = get_bio_node_by_name(drug_name, "drug")
#     duration = (time.time() - start) * 1000

#     xai.add_tool("arangodb", "graph_db", "resolve_drug")
#     xai.add_span("retrieval", round(duration, 2), outputs={"found": bool(drug)})

#     if not drug:
#         return {
#             "data": {"error": "Drug not found in biomedical KG"},
#             "trace": xai.finalize()
#         }

#     aql = """
#     FOR v,e IN 1..1 ANY @start edges
#       FILTER v.source_file == "medical_csv"
#       LIMIT 200
#       RETURN {
#         type: v.entity_type,
#         name: v.raw.name,
#         relation: e.relation
#       }
#     """

#     start = time.time()
#     related = list(db.aql.execute(aql, bind_vars={"start": drug["_id"]}))
#     duration = (time.time() - start) * 1000

#     xai.add_span(
#         "graph_reasoning",
#         round(duration, 2),
#         outputs={"relationships": len(related)}
#     )

#     return {
#         "data": {
#             "input": {"type": "drug", "name": drug["raw"]["name"]},
#             "count": len(related),
#             "related": related
#         },
#         "trace": xai.finalize()
#     }


# # =========================================================
# # UNIFIED BIOMEDICAL LOOKUP + LLM
# # =========================================================

# @router.get("/lookup/{name}")
# def biomedical_lookup_with_llm(name: str, request: Request):
#     xai: XAIContext = request.state.xai
#     xai.trace["request"]["inputs"] = {"name": name}

#     start = time.time()
#     node = resolve_bio_node_any_type(name)
#     duration = (time.time() - start) * 1000

#     xai.add_tool("arangodb", "graph_db", "resolve_biomedical_entity")
#     xai.add_span("retrieval", round(duration, 2), outputs={"found": bool(node)})

#     if not node:
#         return {
#             "data": {"error": "Entity not found in biomedical KG"},
#             "trace": xai.finalize()
#         }

#     aql = """
#     FOR v,e IN 1..1 ANY @start edges
#       FILTER v.source_file == "medical_csv"
#       LIMIT 50
#       RETURN {
#         type: v.entity_type,
#         name: v.raw.name,
#         relation: e.relation
#       }
#     """

#     start = time.time()
#     related = list(db.aql.execute(aql, bind_vars={"start": node["_id"]}))
#     duration = (time.time() - start) * 1000

#     xai.add_span(
#         "graph_reasoning",
#         round(duration, 2),
#         outputs={"relationships": len(related)}
#     )

#     prompt = f"""
# You are a biomedical expert.

# Entity:
# Type: {node['entity_type']}
# Name: {node['raw']['name']}

# Known biomedical relationships:
# {related}

# Explain:
# 1. What this entity is
# 2. Its biomedical relevance
# 3. Clinical implications

# Keep it concise and factual.
# """

#     start = time.time()
#     llm_answer = ollama(prompt)
#     duration = (time.time() - start) * 1000

#     xai.trace["inference"]["model"] = "ollama"
#     xai.trace["inference"]["raw_response"] = llm_answer
#     xai.add_span("inference", round(duration, 2))

#     return {
#         "data": {
#             "entity": {
#                 "type": node["entity_type"],
#                 "name": node["raw"]["name"]
#             },
#             "kg_facts": related,
#             "llm_summary": llm_answer
#         },
#         "trace": xai.finalize()
#     }
from fastapi import APIRouter, Request, Query
from arangodb.arango_client import get_db
from llm.ollama_client import ollama
import time
import json

router = APIRouter(prefix="/biomedical", tags=["Biomedical KG"])
db = get_db()


# =========================================================
# Helper: resolve biomedical node by name (any type)
# =========================================================
def resolve_bio_node_any_type(name: str):
    aql = """
    FOR n IN nodes
      FILTER n.source_file == "medical_csv"
      FILTER n.entity_type IN ["drug", "disease", "gene", "protein"]
      FILTER LIKE(LOWER(n.raw.name), LOWER(@name), true)
      LIMIT 1
      RETURN n
    """
    res = list(db.aql.execute(aql, bind_vars={"name": name}))
    return res[0] if res else None


# =========================================================
# 🔥 BIOMEDICAL LOOKUP WITH FULL TRACEABILITY
# =========================================================
@router.get("/lookup/{name}")
def biomedical_lookup_with_llm(name: str, request: Request):

    xai = request.state.xai

    # ----------------------------
    # VALIDATION
    # ----------------------------
    xai.add_reasoning_decision(
        step="validation",
        claim="Request structure valid",
        confidence=1.0,
        evidence={"entity_name_present": bool(name)}
    )

    # ----------------------------
    # RETRIEVAL (KG)
    # ----------------------------
    start = time.time()
    node = resolve_bio_node_any_type(name)
    retrieval_ms = (time.time() - start) * 1000

    xai.add_span(
        component="retrieval",
        duration_ms=round(retrieval_ms, 2),
        outputs={"found": bool(node)}
    )

    xai.add_reasoning_decision(
        step="retrieval",
        claim="Biomedical entity resolved from KG",
        confidence=1.0 if node else 0.0,
        evidence={
            "entity_name": name,
            "entity_type": node["entity_type"] if node else None
        }
    )

    if not node:
        return {"error": "Entity not found in biomedical KG"}

    # ----------------------------
    # GRAPH REASONING (1-hop)
    # ----------------------------
    start = time.time()
    aql = """
    FOR v,e IN 1..1 ANY @start edges
      FILTER v.source_file == "medical_csv"
      LIMIT 50
      RETURN {
        type: v.entity_type,
        name: v.raw.name,
        relation: e.relation
      }
    """
    related = list(db.aql.execute(aql, bind_vars={"start": node["_id"]}))
    graph_ms = (time.time() - start) * 1000

    xai.add_span(
        component="graph_reasoning",
        duration_ms=round(graph_ms, 2),
        outputs={"relationships": len(related)}
    )

    # ----------------------------
    # PROMPT
    # ----------------------------
    prompt = f"""
You are a biomedical expert.

Entity:
Type: {node['entity_type']}
Name: {node['raw']['name']}

Known biomedical relationships:
{json.dumps(related, indent=2)}

Explain:
1. What this entity is
2. Its biomedical relevance
3. How these relationships matter clinically

Keep it concise and factual.
"""

    prompt_hash = xai.record_prompt(prompt)

    xai.add_reasoning_decision(
        step="prompt_construction",
        claim="Prompt grounded on KG relationships",
        confidence=0.95,
        evidence={"prompt_hash": prompt_hash}
    )

    # ----------------------------
    # INFERENCE (LLM)
    # ----------------------------
    llm_answer = ollama(prompt, xai=xai)

    xai.add_reasoning_decision(
        step="inference",
        claim="LLM generated biomedical explanation",
        confidence=0.5,
        evidence={
            "model": xai.trace["inference"]["model"],
            "tokens_output": xai.trace["inference"]["tokens_output"],
            "latency_ms": xai.trace["inference"]["latency_ms"]
        }
    )

    # ----------------------------
    # GROUNDING / QUALITY
    # ----------------------------
    risk = 0.0

    if xai.trace["inference"]["tokens_output"] > 2 * xai.trace["inference"]["tokens_input"]:
        risk += 0.3

    xai.add_reasoning_decision(
        step="grounding_validation",
        claim="Answer grounded in KG relationships",
        confidence=1.0 - risk,
        evidence={"hallucination_risk": risk}
    )

    xai.finalize_reasoning(risk)
    xai.set_versions()

    # ----------------------------
    # FINALIZE TRACE
    # ----------------------------
    trace = xai.finalize()

    return {
        "entity": {
            "type": node["entity_type"],
            "name": node["raw"]["name"]
        },
        "kg_facts": related,
        "llm_summary": llm_answer,
        "trace": trace
    }
