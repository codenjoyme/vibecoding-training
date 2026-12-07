## CLI subscription

Any explicitly selected CLI consumer may invoke the [watch CLI](../scripts/watch/SKILL.md) to wait for ready work in its chosen log. It returns the selected UPD number and canonical heading line on exit 0; the consumer owns dispatch/start/read/write, process startup, and whether to wait again under [CLI subscription runtime](runtime-cli.md). Exit 2 means missing file, 3 an explicit runtime bound, 4 the consecutive-error limit and 130 interruption; retry consciously. This is a subscription capability, not an IDE poll or a Copilot launcher.

Consumer-specific integration instructions belong to the consumer. This feature exposes its protocol and tools without discovering, naming or loading its consumers.
