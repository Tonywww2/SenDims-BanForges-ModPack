package sdbf.relics;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.levelgen.structure.*;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.tags.BlockTags;
import java.util.*;

/** The anchor is the local deck centre. All variants in one pool share that point. */
public final class Relic extends Structure {
    private record Part(ResourceLocation id, BlockPos offset) {
        static final Codec<Part> CODEC=RecordCodecBuilder.create(i -> i.group(
            ResourceLocation.CODEC.fieldOf("id").forGetter(Part::id),
            BlockPos.CODEC.fieldOf("offset").forGetter(Part::offset)
        ).apply(i,Part::new));
    }
    static final Codec<Relic> CODEC = RecordCodecBuilder.create(i -> i.group(
        settingsCodec(i), Codec.STRING.fieldOf("site").forGetter(s -> s.site),
        ResourceLocation.CODEC.listOf().fieldOf("templates").forGetter(s -> s.ids),
        BlockPos.CODEC.fieldOf("deck").forGetter(s -> s.deck),
        BlockPos.CODEC.optionalFieldOf("bounds",BlockPos.ZERO).forGetter(s -> s.bounds),
        Part.CODEC.listOf().optionalFieldOf("wings",List.of()).forGetter(s -> s.wings)
    ).apply(i, Relic::new));
    private final String site;
    private final List<ResourceLocation> ids;
    private final BlockPos deck;
    private final BlockPos bounds;
    private final List<Part> wings;

    Relic(StructureSettings settings, String site, List<ResourceLocation> ids, BlockPos deck,
          BlockPos bounds,List<Part> wings) {
        super(settings);
        this.site=site;
        this.ids=List.copyOf(ids);
        this.deck=deck;
        this.bounds=bounds;
        this.wings=List.copyOf(wings);
        if (ids.isEmpty() || !Set.of("deep_mine","deep_cave","deep_acid","deep_roof","deep_shore",
            "under","cloud","ring","belt","tree","surface","end","nether","hive").contains(site))
            throw new IllegalArgumentException("Invalid site " + site);
    }

    @Override public StructureType<?> type() { return Relics.SITE.get(); }

    @Override protected Optional<GenerationStub> findGenerationPoint(GenerationContext c) {
        if (site.startsWith("deep_") && !Relics.deepOne(c)) return Optional.empty();
        var rand=c.random();
        var id=ids.get(rand.nextInt(ids.size()));
        var t=c.structureTemplateManager().getOrCreate(id);
        if (t.getSize().getX()==0) return Optional.empty();
        var size=wings.isEmpty()?t.getSize():bounds;
        int x=c.chunkPos().getMiddleBlockX(), z=c.chunkPos().getMiddleBlockZ();
        if (site.equals("end") && (long)x*x+(long)z*z<1050L*1050L) return Optional.empty();
        Rotation r=Rotation.values()[rand.nextInt(4)];
        boolean swap=r==Rotation.CLOCKWISE_90 || r==Rotation.COUNTERCLOCKWISE_90;
        int w=(swap?size.getZ():size.getX())/2, d=(swap?size.getX():size.getZ())/2;
        int h=size.getY()-deck.getY();
        int y=choose(c,x,z,w,d,h);
        if (y<0 || y-deck.getY()<=c.heightAccessor().getMinBuildHeight()
            || y+h>=c.heightAccessor().getMaxBuildHeight()) return Optional.empty();
        var pos=new BlockPos(x,y,z);
        var origin=pos.subtract(StructureTemplate.transform(deck,Mirror.NONE,r,BlockPos.ZERO));
        return Optional.of(new GenerationStub(pos,b -> {
            b.addPiece(new Ruin(c.structureTemplateManager(),id,origin,r));
            for (Part part:wings) {
                var p=origin.offset(StructureTemplate.transform(part.offset,Mirror.NONE,r,BlockPos.ZERO));
                b.addPiece(new Ruin(c.structureTemplateManager(),part.id,p,r));
            }
        }));
    }

    private static NoiseColumn column(GenerationContext c, int x, int z) {
        return c.chunkGenerator().getBaseColumn(x,z,c.heightAccessor(),c.randomState());
    }
    private static boolean solid(NoiseColumn a,int y) {
        var state=a.getBlock(y);
        return !state.isAir() && state.getFluidState().isEmpty() && !state.is(BlockTags.LEAVES);
    }
    private static boolean clear(NoiseColumn a,int lo,int hi) {
        for (int y=lo;y<=hi;y++) if (!a.getBlock(y).isAir()) return false;
        return true;
    }
    private static int roof(NoiseColumn a,int lo,int hi) {
        for(int y=lo;y<=hi;y++) if(solid(a,y) && solid(a,y+1)) return y;
        return -1;
    }
    private static int floor(NoiseColumn a,int hi,int min) {
        for(int y=hi;y>=min;y--) if(solid(a,y)) return y;
        return -1;
    }

    // Bounded noise queries only, no neighbouring chunk loads, population hooks or global caches.
    private int choose(GenerationContext c,int x,int z,int w,int d,int h) {
        var a=column(c,x,z);
        int top=c.heightAccessor().getMaxBuildHeight()-1;
        switch (site) {
            case "deep_roof":
            case "cloud":
            case "under": {
                boolean acid=site.equals("deep_roof"), under=site.equals("under");
                int lo=acid?12:under?42:Math.max(c.heightAccessor().getMinBuildHeight()+1,1);
                int hi=acid?153:under?145:top-2;
                if (acid && a.getBlock(11).getFluidState().isEmpty()) return -1;
                int ceiling=under? -1:roof(a,lo,hi);
                if (under) {
                    for (int y=hi;y>=lo+h+8;y--) {
                        if (solid(a,y) && solid(a,y+1) && clear(a,y-h-7,y-1)) { ceiling=y; break; }
                    }
                }
                if (ceiling<lo+h+8) return -1;
                // Sample the eaves separately. The central hanger must reach solid rock.
                int low=ceiling;
                for(int dx:new int[]{-1,1}) for(int dz:new int[]{-1,1}) {
                    var side=column(c,x+dx*w*2/3,z+dz*d*2/3);
                    int edge=roof(side,ceiling-h-6,ceiling+8);
                    if (edge!=-1) low=Math.min(low,edge);
                }
                int y=low-h-3;
                if (ceiling-low>18 || y-deck.getY()<=lo || !clear(a,y-deck.getY(),ceiling-1)) return -1;
                return y;
            }
            case "deep_acid":
            case "deep_shore":
                for(int dx:new int[]{-w,0,w}) for(int dz:new int[]{-d,0,d}) {
                    var foot=dx==0 && dz==0?a:column(c,x+dx,z+dz);
                    if (foot.getBlock(11).getFluidState().isEmpty() || !clear(foot,12,16+h)) return -1;
                }
                return site.equals("deep_shore")?13:16;
            case "deep_mine":
            case "deep_cave":
            case "nether":
            case "hive": {
                int min=site.startsWith("deep_")?151:site.equals("nether")?35:Math.max(12,c.chunkGenerator().getSeaLevel()+1);
                int max=site.startsWith("deep_")?299:site.equals("nether")?119:Math.min(top-5,220);
                int n=max-min-h;
                if (n<=0) return -1;
                int first=c.random().nextInt(n);
                for(int i=0;i<n;i++) {
                    int y=min+(i+first)%n;
                    if (solid(a,y) && clear(a,y+1,y+Math.min(h,6))) return y;
                }
                return -1;
            }
            case "ring":
            case "belt": {
                // Offset above the ring plane, or along the exposed face of a mining target.
                int y;
                if(site.equals("belt")) {
                    int rock=floor(a,top,12);
                    if(rock<0 || !solid(a,rock-4)) return -1;
                    y=rock+4;
                } else y=top-h-1-c.random().nextInt(4);
                boolean upper=true, lower=site.equals("ring");
                for(int dx:new int[]{-w,0,w}) for(int dz:new int[]{-d,0,d}) {
                    var col=dx==0 && dz==0?a:column(c,x+dx,z+dz);
                    if (!clear(col,y,y+h)) upper=false;
                    if (lower && !clear(col,5,5+h)) lower=false;
                    if (!upper && !lower) return -1;
                }
                return upper?y:5;
            }
            default: {
                boolean tree=site.equals("tree");
                int cap=tree?92:top;
                int min=tree?38:site.equals("end")?28:Math.max(1,c.chunkGenerator().getSeaLevel()-1);
                int low=floor(a,cap,min), high=low;
                if (low<min || !a.getBlock(low+1).isAir() && !tree) return -1;
                for(int dx:new int[]{-w,0,w}) for(int dz:new int[]{-d,0,d}) {
                    if(dx==0 && dz==0) continue;
                    var col=column(c,x+dx,z+dz);
                    int g=floor(col,cap,min);
                    if(g<min || tree && !clear(col,Math.max(65,g+1),Math.max(65,g+1)+h)) return -1;
                    high=Math.max(high,g);
                    low=Math.min(low,g);
                    if(high-low>(tree?22:w>35?21:10)) return -1;
                }
                if(tree && (high>81 || high-low>30 || !clear(a,Math.max(65,high+1),Math.max(65,high+1)+h))) return -1;
                return tree?Math.max(high+1,66):high;
            }
        }
    }
}
