package in.khakata.game;

final class MediaRange {
    private MediaRange(){}
    static long[] parse(String header,long total) {
        if(total<=0||header==null||!header.matches("bytes=[0-9]*-[0-9]*"))return null;
        String[] p=header.substring(6).split("-", -1);
        try{
            if(p[0].isEmpty()){
                long suffix=Long.parseLong(p[1]);
                if(suffix<=0)return null;
                return new long[]{Math.max(0,total-suffix),total-1};
            }
            long from=Long.parseLong(p[0]), to=p[1].isEmpty()?total-1:Math.min(total-1,Long.parseLong(p[1]));
            return from>=total||to<from?null:new long[]{from,to};
        }catch(NumberFormatException e){return null;}
    }
}
