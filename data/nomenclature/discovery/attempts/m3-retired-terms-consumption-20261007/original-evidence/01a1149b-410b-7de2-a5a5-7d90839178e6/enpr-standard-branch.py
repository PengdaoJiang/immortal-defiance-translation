    precedent_domains = {
        "sinology",
        "philosophy",
        "religious-studies",
        "buddhist-studies",
        "daoist-studies",
        "history",
        "medicine",
        "astronomy",
        "linguistics",
        "general-lexicography",
        "other",
    }
    for row in tables["english-precedents"]:
        prefix = f"data/nomenclature/english-precedents.tsv:{row['_line_number']}"
        item = item_owners.get(row["item_id"])
        if item is None:
            errors.append(f"{prefix}: unknown item_id {row['item_id']!r}")
        if row["domain"] not in precedent_domains:
            errors.append(f"{prefix}: invalid domain {row['domain']!r}")
        if row["evidence_type"] not in {"attested", "analytical-equivalent"}:
            errors.append(f"{prefix}: invalid evidence_type {row['evidence_type']!r}")
        if row["status"] not in NOMENCLATURE_PRECEDENT_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if row["status"] == "verified":
            if item is not None and item["research_status"] not in (
                NOMENCLATURE_ZH_COMPLETE_STATUSES - {"deprecated"}
            ):
                errors.append(
                    f"{prefix}: verified English precedent requires completed Chinese research"
                )
            for field_name in (
                "english_form",
                "source_id",
                "locator",
            ):
                if not row[field_name].strip():
                    errors.append(f"{prefix}: verified precedent requires {field_name}")
            if row["source_id"] and row["source_id"] not in known_research_sources:
                errors.append(
                    f"{prefix}: unknown source_id {row['source_id']!r}"
                )
            source_metadata = research_source_metadata.get(row["source_id"])
            professional_source = bool(
                source_metadata
                and source_metadata["tier"] in PROFESSIONAL_ENGLISH_SOURCE_TIERS
                and source_metadata["source_kind"] in PROFESSIONAL_SOURCE_KINDS
                and source_metadata["authority_level"]
                in {"scholarly", "institutional"}
                and (
                    source_metadata["language"] == "multilingual"
                    or source_metadata["language"].split("-", 1)[0] == "en"
                )
            )
            if not professional_source:
                errors.append(
                    f"{prefix}: verified English precedent requires a qualified English-language professional source"
                )
            else:
                qualified_professional_research[row["item_id"]] += 1
            if row["evidence_type"] == "attested":
                if professional_source:
                    attested_professional_precedents[row["item_id"]] += 1
