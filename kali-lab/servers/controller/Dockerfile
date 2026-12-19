FROM docker:27-cli
RUN apk add --no-cache python3
WORKDIR /app
COPY app.py actions.py console.html ./
EXPOSE 8080
# افتراضياً وضع تنفيذ فعلي؛ غيّره بـ LAB_EXECUTE=0 للتجربة
ENV LAB_LEVEL=2 LAB_EXECUTE=1 LAB_DATA=/data
CMD ["python3", "app.py"]
