# Roots quick reference

For uncompressed, complete HotSpot HPROF files from JDK 21. Run offline after the game exits. The heap limit below is for this separate analyzer.

```powershell
$r='.codex-tmp/heap-roots'
New-Item -ItemType Directory -Force -Path $r | Out-Null
$bin='C:/Program Files/Java/graalvm-jdk-21.0.5+9.1/bin'
& "$bin/javac.exe" -d $r 'docs/tools/heap_growth/roots/Roots.java'
& "$bin/java.exe" -Xmx4G -cp $r Roots 'local.hprof' | Tee-Object "$r/paths.txt"
& "$bin/java.exe" -Xmx4G '-DrealRoots=true' -cp $r Roots 'local.hprof' | Tee-Object "$r/strict.txt"
```

The default search matches ClientLevel, LocalPlayer, and IrisRenderingPipeline. An optional Java class-name regex after the file replaces that filter. To avoid a known owner and expose other paths, add '-DskipField=someClass\.someField$' before -cp. This expression matches the declaring class name followed by a dot and the field name. The default output is capped at 200 matches. Override with '-DmaxTargets=N'.

Three sequential passes collect class layouts and rank objects, build the compact graph, then recover the original field and array labels on selected paths. The default BFS combines explicit roots with synthetic roots representing static fields of loaded classes. Use realRoots mode for explicit HPROF root evidence. Each search shows one shortest path per object in the represented graph. Equal-length paths can have different owners. IDs are scoped to one dump. Excludes java.lang.ref.Reference.referent and discovered, which covers weak, soft, and phantom reference shortcuts. Supports aligned IDs, static fields, superclass and class loader metadata, object fields and object arrays. VM-internal edges which the dump does not represent and implicit class dependencies are not reconstructed. A missing path is inconclusive by itself. No retained-size calculation is performed.

Smoke test from the project root, using a new output filename for each heap dump.

```powershell
& "$bin/javac.exe" -d $r docs/tools/heap_growth/roots/Fixture.java
& "$bin/java.exe" -Xmx80m -XX:+UseZGC -XX:+ZGenerational -cp $r Fixture "$r/sample.hprof"
& "$bin/java.exe" -Xmx256m -cp $r Roots "$r/sample.hprof"
& "$bin/java.exe" -Xmx256m '-DrealRoots=true' -cp $r Roots "$r/sample.hprof"
& "$bin/java.exe" -Xmx256m '-DskipField=Fixture\.retained$' -cp $r Roots "$r/sample.hprof"
```

Expected four ordinary paths, four strict paths, then one surviving path and three No strong path entries. The longer retained chain passes through List.elementData, slot 1, and an inherited ptr field. A different short path through Reference.referent is forbidden.
