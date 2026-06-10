import sqlparse

def validate_sql(sql):

    statements = sqlparse.parse(sql)

    if len(statements) != 1:
        return False

    parsed = statements[0]

    if parsed.get_type() != "SELECT":
        return False

    return True