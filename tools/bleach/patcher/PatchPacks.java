import java.lang.classfile.*;
import java.lang.classfile.instruction.*;
import java.lang.constant.*;
import java.nio.file.*;

/** Adds "bleach" to JjkContent.PACKS: List.of("jjk","fma") -> List.of("jjk","fma","bleach"). */
public class PatchPacks {
    public static void main(String[] a) throws Exception {
        Path in = Path.of(a[0]), out = Path.of(a[1]);
        ClassFile cf = ClassFile.of();
        ClassModel cm = cf.parse(Files.readAllBytes(in));
        int[] hits = {0};
        byte[] bytes = cf.transformClass(cm, ClassTransform.transformingMethodBodies(
            m -> m.methodName().equalsString("<clinit>"),
            (cb, e) -> {
                if (e instanceof InvokeInstruction inv && inv.opcode() == Opcode.INVOKESTATIC
                        && inv.owner().asInternalName().equals("java/util/List")
                        && inv.name().equalsString("of")
                        && inv.type().equalsString("(Ljava/lang/Object;Ljava/lang/Object;)Ljava/util/List;")
                        && hits[0] == 0) {
                    hits[0]++;
                    cb.ldc("bleach");
                    cb.invokestatic(ClassDesc.of("java.util.List"), "of",
                        MethodTypeDesc.ofDescriptor("(Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)Ljava/util/List;"), true);
                } else cb.with(e);
            }));
        if (hits[0] != 1) throw new IllegalStateException("pattern not found");
        Files.write(out, bytes);
        System.out.println("patched PACKS");
    }
}
