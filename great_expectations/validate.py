import great_expectations as gx
from great_expectations.expectations import (
    ExpectColumnToExist,
    ExpectColumnValuesToNotBeNull,
    ExpectColumnValuesToBeInSet,
    ExpectColumnValuesToBeUnique,
)

DB_USER = "btrack"
DB_PASS = "btrack123"
DB_NAME = "btrack_db"
DB_HOST = "host.docker.internal"
DB_PORT = "5432"
SCHEMA  = "bronze"
TABLE   = "leads"

CONNECTION_STRING = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

context = gx.get_context(mode="ephemeral")

datasource = context.data_sources.add_postgres(
    name="btrack_postgres",
    connection_string=CONNECTION_STRING,
)

data_asset = datasource.add_table_asset(
    name="leads_asset",
    table_name=TABLE,
    schema_name=SCHEMA,
)

batch_definition = data_asset.add_batch_definition_whole_table("leads_batch")

suite = context.suites.add(
    gx.ExpectationSuite(name="leads_suite")
)

suite.add_expectation(ExpectColumnToExist(column="id"))
suite.add_expectation(ExpectColumnToExist(column="name"))
suite.add_expectation(ExpectColumnToExist(column="email"))
suite.add_expectation(ExpectColumnToExist(column="company"))
suite.add_expectation(ExpectColumnToExist(column="status"))
suite.add_expectation(ExpectColumnToExist(column="created_at"))
suite.add_expectation(ExpectColumnValuesToNotBeNull(column="id"))
suite.add_expectation(ExpectColumnValuesToNotBeNull(column="email"))
suite.add_expectation(ExpectColumnValuesToBeUnique(column="id"))
suite.add_expectation(ExpectColumnValuesToBeInSet(
    column="status",
    value_set=["new", "contacted", "qualified", "lost"]
))

validation_definition = context.validation_definitions.add(
    gx.ValidationDefinition(
        name="leads_validation",
        data=batch_definition,
        suite=suite,
    )
)

results = validation_definition.run()

print("\n========== VALIDATION RESULTS ==========")
print(f"Success: {results.success}")
print(f"Total expectations: {len(results.results)}")
passed = sum(1 for r in results.results if r.success)
failed = sum(1 for r in results.results if not r.success)
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if not results.success:
    print("\n--- FAILED EXPECTATIONS ---")
    for r in results.results:
        if not r.success:
            print(f"  ✗ {r.expectation_config.type} | kwargs: {r.expectation_config.kwargs}")
else:
    print("\nAll expectations passed. Data is clean.")