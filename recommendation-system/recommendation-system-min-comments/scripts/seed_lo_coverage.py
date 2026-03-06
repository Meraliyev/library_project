from storage.postgres import PostgresStore
from api.settings import settings


def main():
    pg = PostgresStore(settings.DB_URL)
    pg.create_tables()

    pg.upsert_lo_coverage("CLO-1", "kk", cover=0.35, target=0.70)
    pg.upsert_lo_coverage("CLO-2", "kk", cover=0.20, target=0.65)
    pg.upsert_lo_coverage("CLO-3", "kk", cover=0.45, target=0.75)
    pg.upsert_lo_coverage("CLO-4", "kk", cover=0.30, target=0.60)

    print("Seeded.")


if __name__ == "__main__":
    main()
