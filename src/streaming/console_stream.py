# CODE:33  Step 5.2 - live demo: print every new file in the terminal (stop with Ctrl+C)
from pyspark.sql import SparkSession

SCHEMA = "market string, crop string, date date, price double"
spark = (SparkSession.builder.appName("CODE33_console_stream").config("spark.driver.memory", "1g")
         .config("spark.ui.showConsoleProgress", "false").config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
rows = (spark.readStream.schema(SCHEMA).option("header", True).option("pathGlobFilter", "*.csv")
        .csv("hdfs://localhost:9000/user/SAM/agri/stream/demo"))
rows.writeStream.format("console").option("numRows", 5).trigger(processingTime="3 seconds").start().awaitTermination()
