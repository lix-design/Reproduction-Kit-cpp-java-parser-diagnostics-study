import com.sun.source.tree.*;
import com.sun.source.util.*;
import javax.tools.*;
import java.util.*;
import java.nio.file.*;

public class ParseDump {
    public static void main(String[] args) throws Exception {
        JavaCompiler jc = ToolProvider.getSystemJavaCompiler();
        DiagnosticCollector<JavaFileObject> dc = new DiagnosticCollector<>();
        StandardJavaFileManager fm = jc.getStandardFileManager(dc, null, null);
        Iterable<? extends JavaFileObject> units = fm.getJavaFileObjects(Paths.get(args[0]));
        JavacTask task = (JavacTask) jc.getTask(null, fm, dc, null, null, units);
        Iterable<? extends CompilationUnitTree> trees = task.parse();   // parse phase only
        for (CompilationUnitTree cu : trees) {
            new TreeScanner<Void, Integer>() {
                @Override public Void scan(Tree t, Integer d) {
                    if (t == null) return null;
                    String k = t.getKind().toString();
                    if (t instanceof ClassTree || t instanceof MethodTree || t instanceof BlockTree
                        || t instanceof VariableTree || t instanceof ReturnTree || t instanceof BinaryTree
                        || t instanceof TypeCastTree || t instanceof NewClassTree || t instanceof ExpressionStatementTree
                        || t instanceof IdentifierTree || t instanceof ParenthesizedTree || t instanceof UnaryTree
                        || t instanceof MethodInvocationTree || t instanceof LiteralTree || t instanceof ErroneousTree
                        || t instanceof MemberSelectTree) {
                        String extra = "";
                        if (t instanceof IdentifierTree) extra = " " + ((IdentifierTree) t).getName();
                        if (t instanceof VariableTree) extra = " " + ((VariableTree) t).getName();
                        if (t instanceof MethodTree) extra = " " + ((MethodTree) t).getName();
                        if (t instanceof ClassTree) extra = " " + ((ClassTree) t).getSimpleName();
                        System.out.println("  ".repeat(d) + k + extra);
                        return super.scan(t, d + 1);
                    }
                    return super.scan(t, d);
                }
            }.scan(cu, 0);
        }
        for (Diagnostic<? extends JavaFileObject> d : dc.getDiagnostics())
            System.out.println("PARSE-DIAG line " + d.getLineNumber() + ": " + d.getMessage(null));
    }
}
