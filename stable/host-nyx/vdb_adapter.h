/* Host-only adapter for the real upstream LVGL lv_vletter implementation. */
typedef int32_t lv_coord_t;
typedef uint32_t lv_color_t;
typedef uint8_t lv_opa_t;
typedef struct {lv_coord_t x,y;} lv_point_t;
typedef struct {lv_coord_t x1,y1,x2,y2;} lv_area_t;
typedef struct {lv_area_t area; lv_color_t *buf;} lv_vdb_t;
typedef struct {struct {void (*vdb_wr)(uint8_t *,uint32_t,lv_coord_t,lv_coord_t,lv_color_t,lv_opa_t);} driver;} lv_disp_t;
#define LV_OPA_MIN 1
#define LV_OPA_MAX 254
#define LV_OPA_COVER 255
#define LV_COLOR_SCREEN_TRANSP 0
#define LV_LOG_WARN(x) assert(!"Unexpected upstream draw warning")
#define WIDTH 640
#define HEIGHT 40
static lv_color_t pixels[WIDTH*HEIGHT+2];
static lv_vdb_t vdb={{0,0,WIDTH-1,HEIGHT-1},pixels+1};
static int left,right,top,bottom;
static void put_pixel(uint8_t *buf,uint32_t stride,lv_coord_t x,lv_coord_t y,lv_color_t color,lv_opa_t opacity)
{
    assert(buf==(uint8_t *)vdb.buf && stride==WIDTH);
    assert(x>=left&&x<=right&&y>=top&&y<=bottom);
    assert(color==0xffffffffu && opacity>0);
    lv_color_t *at=(lv_color_t *)buf+y*stride+x;
    assert(*at==0);  /* No glyph may write twice or overlap a neighbour. */
    *at=opacity;
}
static lv_disp_t disp={{put_pixel}};
static lv_vdb_t *lv_vdb_get(void){return &vdb;}
static lv_disp_t *lv_disp_get_active(void){return &disp;}
static uint32_t lv_area_get_width(const lv_area_t *a){return a->x2-a->x1+1;}
static lv_color_t lv_color_mix(lv_color_t a,lv_color_t b,lv_opa_t opacity)
{
    /* The custom VDB writer must be used in this harness. */
    (void)a;(void)b;(void)opacity;assert(!"Unexpected blend path");return 0;
}
