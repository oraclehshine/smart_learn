class OssService:
    """OSS 访问服务占位。

    视频、文案、课件正文都应放在 OSS 中；
    数据库只保存 bucket_name、object_key、摘要和处理状态。
    """

    def build_object_ref(self, bucket_name: str, object_key: str) -> dict:
        return {"bucket_name": bucket_name, "object_key": object_key}
