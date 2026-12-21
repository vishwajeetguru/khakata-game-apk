package in.khakata.game;
import java.util.Arrays;
public final class MediaRangeTest {
  static void check(String input,long length,long... expected){
    long[] result=MediaRange.parse(input,length);
    if(expected.length==0 ? result!=null : !Arrays.equals(result,expected))
      throw new AssertionError(input+" -> "+Arrays.toString(result));
  }
  public static void main(String[] args){
    check("bytes=0-99",1000,0,99);check("bytes=5-",1000,5,999);check("bytes=-15",1000,985,999);
    check("bytes=90-5000",100,90,99);check("bytes=-5000",100,0,99);check("bytes=-0",100);
    check("bytes=101-",100);check("bytes=9-5",100);check("bytes=1-3,7-9",100);
    check("bytes=900000000000000000000000-",100);
    System.out.println("PASS: 10 bundled media Range cases");
  }
}
