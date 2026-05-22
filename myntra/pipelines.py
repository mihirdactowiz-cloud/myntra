from itemadapter import ItemAdapter
import pymysql


class MyntraPipeline:

    def open_spider(self, spider):

        self.conn = pymysql.connect(
            host="localhost",
            user="root",
            password="actowiz",
            database="myntra"
        )

        self.cursor = self.conn.cursor()

        # CREATE TABLE
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_links (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_url TEXT,
            status BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY unique_url (product_url(255))
        )
        """)

        self.conn.commit()

        # BULK INSERT LIST
        self.data_to_insert = []

    def process_item(self, item, spider):

        self.data_to_insert.append(
            (item["product_url"],)
        )

        # INSERT EVERY 1000 RECORDS
        if len(self.data_to_insert) >= 1000:

            self.cursor.executemany(
                """
                INSERT IGNORE INTO product_links (product_url)
                VALUES (%s)
                """,
                self.data_to_insert
            )

            self.conn.commit()

            print(f"Inserted {len(self.data_to_insert)} rows")

            self.data_to_insert.clear()

        return item

    def close_spider(self, spider):

        # INSERT REMAINING DATA
        if self.data_to_insert:

            self.cursor.executemany(
                """
                INSERT IGNORE INTO product_links (product_url)
                VALUES (%s)
                """,
                self.data_to_insert
            )

            self.conn.commit()

            print(f"Inserted remaining {len(self.data_to_insert)} rows")

        self.cursor.close()
        self.conn.close()