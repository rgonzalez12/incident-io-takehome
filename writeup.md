# Catalog Importer Take-Home: Process Write-Up

## The Process

The assignment was straightforward: take a CSV file containing data about teams, people, and products, and import it into the incident.io catalog using the catalog-importer CLI. What seemed simple on paper turned into a surprisingly educational experience, working through real-world pains.

I started by setting up the basics: I created a Slack workspace, signed up for an incident.io trial account, connected the two, and generated an API key with the catalog read/write permissions. Since I'm on Windows, I couldn't use Homebrew to install the catalog-importer, so I installed it via Go instead. All of this was actually super easy and intuitive. The real work started when I sat down with the CSV file and the catalog-importer documentation.

## Challenges

The first and most obvious roadblock was that CSV files aren't supported for the importer. Currently, it only accepts JSON, YAML, and Jsonnet, but not CSV. The instructions don't mention this, so I think this was intentional. I wrote a small Python script to run the conversion, but it wasn't as simple as just dumping the CSV into a JSON array. CSV's are flat files where every row contains all four columns mashed together, but the catalog needs three separate entity types that reference each other. Teams, products, and people needed to be their own catalog type with relationships between them.

This meant I had to think about modeling the data a bit before writing any code. I needed to deduplicate teams and products since the same team name appears many times across rows, and I needed to generate stable, unique IDs for each entry so they could reference each other. I chose to slug the display names into URL-safe identifiers, turning Cloud Compute into cloud-compute and using those as external IDs where I needed them.

When I was reviewing the data, I noticed that User Dashboard is worked on by people from both the Frontend and Backend teams. This meant the product-to-team relationship isn't one-to-one, and I had to decide whether to model that as an array of team references or lose the data. I went with the array option, which meant the Product type's Teams attribute needed the array flag set to true in the importer config.

The CSV also contained names with special characters. Mia Muller has an umlaut, Sofia Garcia has an accent, and Liam O'Connor has an apostrophe. My initial script produced some garbage outputs for the Unicode characters because of an encoding mismatch between utf-8-sig and how the file was actually encoded. I had to check the raw bytes to confirm the file was plain UTF-8 and adjust it. The slugify function also needed to handle these characters, stripping apostrophes and normalizing accented letters into their ASCII equivalents for the IDs while keeping the original characters in the display names.

Building the Jsonnet config brought its own set of issues. My first try failed because local is a reserved keyword in Jsonnet. When you write a source config with a local key, the Jsonnet parser thinks you're declaring a variable. The quick and easy fix here was to quote it as a string, but this isn't mentioned anywhere in the documentation, and the error message doesn't make it obvious. I also forgot to include a sync_id field, which is required but wasn't really clear from the examples I was using. The error message for this was helpful once I saw it, but the format requirements for the sync_id should be talked about a bit more.

My biggest blocker was dealing with the existing Team catalog type. When you create an incident.io account and connect Slack, the system automatically creates a Team type with built-in attributes for Members and Escalation Paths. When my importer config tried to sync the Team type with an empty attributes list, the API rejected it because you can't remove externally synced attributes. First, I tried to work around this by creating a separate type called OrgTeam, but the free trial plan has a limit on custom catalog types, and between the existing Team type and my new OrgTeam, Product, and Person types, I went over the allowance.

I couldn't delete the existing Team type through the dashboard or the API because it's tied to the internal teams feature. The key was to include the existing Members and Escalation Paths attributes in my config using the schema_only flag, which told the importer to preserve those attributes in the schema without trying to provide data for them. This let me reuse the existing Team type while still importing my own team entries in tandem with the built-in schema. This was probably the hardest part of the whole thing and required really digging into how the importer interacts with types it didn't originally create.

Once all of these wrinkles were smoothed out, the actual sync went smoothly. Seven teams, ten products, and sixteen people all imported cleanly with their relationships intact.

## Documentation Feedback

If I were a customer going through this process for the first time, there are a few spots where the documentation could save a ton of time and hassle.

The most impactful change would be mentioning the local keyword conflict somewhere visible. This is a Jsonnet-specific thing that anyone using the local file source will hit, and the error message from the Jsonnet parser is a bit convoluted. A small note in the source documentation saying to quote the key would prevent a lot of confusion.

The sync_id field should be featured a LOT more in the getting started flow. The init command generates a config with it, but if you're building your config from scratch using the documentation, it's easy to miss until the validator tells you it's required.

It would also be good to document the interaction between the catalog-importer and pre-existing system-created types. The Team type collision caught me off guard, and the schema_only workaround isn't really intuitive. A section explaining how to work with types that already exist in your catalog, especially the ones created automatically by integrations, would be very helpful.

Finally, for users who are starting with CSV data, even a brief mention that CSV isn't directly supported, along with a suggested approach for conversion, would smooth out the onboarding experience. The importer is flexible enough to handle this through the exec source or a preprocessing step, but you have to figure that out on your own.

Overall, the catalog-importer is a super well-designed tool. The dry-run mode is boss for iterating safely, the error messages are generally clear, and the pipeline model of sources and outputs is intuitive once you get a feel for it. The roughness here is mostly around documentation gaps for edge cases that actual users will definitely encounter at some point or another.
